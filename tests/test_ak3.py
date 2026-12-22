import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import build


class Ak3DeviceCheckTests(unittest.TestCase):
    def test_device_aliases_and_property_precedence(self):
        template = build.ROOT / 'ak3'
        backend = (template / 'META-INF/com/google/android/update-binary').read_text()
        getter = next(line for line in backend.splitlines() if line.startswith('file_getprop()'))
        start = backend.index('do_devicecheck() {')
        checker = backend[start:backend.index('\nint2ver() {', start)]
        script = '\n'.join([getter, checker, r'''
            getprop() {
                case "$1" in
                    ro.product.vendor.device) printf '%s\n' "$TEST_VENDOR_DEVICE" ;;
                    ro.vendor.product.device) printf '%s\n' "$TEST_LEGACY_VENDOR" ;;
                    ro.product.device) printf '%s\n' "$TEST_PRODUCT_DEVICE" ;;
                    ro.build.product) printf '%s\n' "$TEST_BUILD_PRODUCT" ;;
                esac
            }
            ui_print() { :; }
            abort() { exit 17; }
            do_devicecheck
        '''])
        fields = ('TEST_VENDOR_DEVICE', 'TEST_LEGACY_VENDOR', 'TEST_PRODUCT_DEVICE', 'TEST_BUILD_PRODUCT')
        cases = (
            (('OP6113L1', '', 'OP6113L1', ''), 0),
            (('', 'OP6113L1', '', ''), 0),
            (('', '', 'ktm', ''), 0),
            (('', '', '', 'ktm'), 0),
            (('another-device', '', 'ktm', ''), 17),
            (('', 'another-device', 'OP6113L1', ''), 17),
            (('', '', 'another-device', 'ktm'), 17),
            (('OP6113L1-other', '', '', ''), 17),
            (('', '', '', ''), 17),
        )
        for values, status in cases:
            with self.subTest(properties=values):
                env = {**os.environ, **dict(zip(fields, values))}
                result = subprocess.run(['sh', '-c', script], cwd=template, env=env,
                                        text=True, capture_output=True)
                self.assertEqual(result.returncode, status, result.stderr)


class Ak3PackagingTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        root_patch = patch.object(build, 'ROOT', self.root)
        self.addCleanup(root_patch.stop)
        self.config, _ = build.profile_rules.normalize({}, 'ace6-minimal-6.6')
        self.lock = build.profile_rules.read_json(
            build.ROOT / 'manifests/locks/ace6-minimal-6.6.lock.json',
        )
        self.template = self.root / 'ak3'
        shutil.copytree(build.ROOT / 'ak3', self.template)
        root_patch.start()
        self.kernel = self.root / 'kernel'
        self.image = self.kernel / 'arch/arm64/boot/Image'
        self.image.parent.mkdir(parents=True)
        self.image.write_bytes(b'packaging test image\n')
        self.image_record = {'sha256': build.hash_file(self.image)}
        self.out = self.root / 'out'

    def package(self):
        package_name, _ = build.prepare_package(self.kernel, self.config, self.lock, self.root / 'work',
                                               self.out, self.image_record, 1700000000)
        return self.out / package_name

    def add_template_file(self, name, lock=False):
        path = self.template / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('AK3 packaging test input\n')
        if lock:
            self.lock['local_files'].append({'path': f'ak3/{name}', 'sha256': build.hash_file(path)})
        return path

    def test_packaging_preserves_only_locked_files_and_the_selected_image(self):
        optional = self.add_template_file('notes/Release [test].txt', lock=True)
        (self.template / 'empty-not-in-lock').mkdir()
        with patch.dict(os.environ, {'ZIPOPT': '-D', 'ZIP': '-D'}):
            package_path = self.package()
        with ZipFile(package_path) as archive:
            expected = {entry['path'].removeprefix('ak3/') for entry in self.lock['local_files']
                        if entry['path'].startswith('ak3/')}
            self.assertEqual({entry.filename for entry in archive.infolist() if not entry.is_dir()},
                             expected | {'Image'})
            self.assertEqual(archive.read('Image'), self.image.read_bytes())
            self.assertEqual(archive.read('notes/Release [test].txt'), optional.read_bytes())
            self.assertIn('notes/', archive.namelist())
            self.assertNotIn('empty-not-in-lock/', archive.namelist())
            self.assertIsNone(archive.testzip())

    def test_packaging_generated_entry_modes_are_independent_of_umask(self):
        package_hashes = []
        for image_mode, mask in ((0o700, 0o077), (0o755, 0o022)):
            self.image.chmod(image_mode)
            work = self.root / f'work-{mask:o}'
            out = self.root / f'out-{mask:o}'
            old_mask = os.umask(mask)
            try:
                name, _ = build.prepare_package(self.kernel, self.config, self.lock, work,
                                                out, self.image_record, 1700000000)
            finally:
                os.umask(old_mask)
            package_hashes.append(build.hash_file(out / name))
        self.assertEqual(package_hashes[0], package_hashes[1])

    def test_unlocked_file_is_rejected_before_packaging(self):
        self.add_template_file('notes/local.txt')
        with self.assertRaisesRegex(build.BuildError, 'undeclared=.*notes/local.txt'):
            self.package()
        self.assertEqual(list(self.out.glob('*.zip')), [])

    def test_missing_locked_file_is_rejected(self):
        (self.template / 'LICENSE').unlink()
        with self.assertRaisesRegex(build.BuildError, 'missing=.*LICENSE'):
            self.package()

    def test_changed_locked_file_is_rejected(self):
        (self.template / 'LICENSE').write_text('changed test data\n')
        with self.assertRaisesRegex(build.BuildError, 'AK3 template hash changed: LICENSE'):
            self.package()

    def test_symlink_is_rejected_even_for_identical_locked_content(self):
        source = self.template / 'LICENSE'
        moved = self.root / 'LICENSE'
        source.rename(moved)
        source.symlink_to(moved)
        with self.assertRaisesRegex(build.BuildError, 'unsupported AK3 template entry: LICENSE'):
            self.package()

    def test_template_cannot_supply_another_kernel(self):
        self.add_template_file('bzImage', lock=True)
        with self.assertRaisesRegex(build.BuildError, 'cannot provide the kernel payload'):
            self.package()

    def test_staged_image_must_match_the_verified_image(self):
        self.image.write_bytes(b'changed after recording the hash\n')
        with self.assertRaisesRegex(build.BuildError, 'Image changed during AK3 packaging'):
            self.package()

    def test_build_name_with_apostrophe_preserves_installer_syntax(self):
        self.config['identity']['build_user'] = "O'Connor"
        with ZipFile(self.package()) as archive:
            text = archive.read('anykernel.sh').decode()
            self.assertIn("kernel.string=Ace6 Kernel | Build by O'Connor\n", text)
            result = subprocess.run(['sh', '-n'], input=text, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
