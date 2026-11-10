"""Behavioral regression checks; all desktop commands use isolated fixtures."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


class Scripts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.bin = self.home / 'bin'
        self.bin.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), TMPDIR=str(self.home),
                        PATH=f'{self.bin}:/usr/bin:/bin', XDG_STATE_HOME=str(self.home / 'state'))
        self.env['XDG_CONFIG_HOME'] = str(self.home / '.config')
        self.stub('notify-send', 'exit 0')

    def stub(self, name, body):
        file = self.bin / name
        file.write_text('#!/bin/sh\n' + body + '\n')
        file.chmod(0o755)

    def run_script(self, path, *args):
        return subprocess.run([str(ROOT / path), *args], env=self.env,
                              capture_output=True, text=True, timeout=10)

    def test_screenshot_cancel_is_success_and_cleans_temp(self):
        self.stub('slurp', 'exit 1')
        result = self.run_script('configs/hypr/hypr/scripts/screenshot-area.sh')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(self.home.glob('*.png')), [])

    def test_clipboard_cancel_does_not_replace_contents(self):
        self.stub('cliphist', 'case "$1" in list) echo "1 old";; decode) cat;; esac')
        self.stub('wofi', 'exit 1')
        self.stub('wl-copy', 'touch "$HOME/clipboard-overwritten"')
        result = self.run_script('configs/hypr/hypr/scripts/clipboard.sh')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.home / 'clipboard-overwritten').exists())

    def test_no_updates_is_success(self):
        self.stub('checkupdates', 'exit 2')
        result = self.run_script('configs/waybar/waybar/scripts/pacman_updates.sh')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), '0')

    def test_login_recovers_waybar_after_previous_display_failure(self):
        self.stub('dbus-update-activation-environment', 'touch "$HOME/environment-ready"')
        self.stub('systemctl', '''
shift # --user
case "$1" in
  is-failed) exit 0 ;;
  reset-failed)
    test -f "$HOME/environment-ready" || exit 1
    touch "$HOME/start-limit-cleared" ;;
  start)
    test -f "$HOME/start-limit-cleared" || { echo start-limit-hit >&2; exit 1; }
    touch "$HOME/services-started" ;;
esac''')
        result = self.run_script('configs/hypr/hypr/scripts/session-start.sh')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.home / 'services-started').exists())

    def test_login_starts_waybar_when_unit_is_not_loaded_yet(self):
        self.stub('dbus-update-activation-environment', 'exit 0')
        self.stub('systemctl', '''
shift # --user
case "$1" in
  is-failed) exit 1 ;;
  reset-failed) echo 'Unit waybar.service not loaded' >&2; exit 1 ;;
  start) touch "$HOME/services-started" ;;
esac''')
        result = self.run_script('configs/hypr/hypr/scripts/session-start.sh')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.home / 'services-started').exists())

    def test_installers_preserve_real_systemd_dropin_directories(self):
        self.stub('gsettings', 'exit 0')
        self.stub('systemctl', 'exit 0')
        user = self.home / '.config/systemd/user'
        user.mkdir(parents=True)
        for script in ['scripts/setup-desktop.sh', 'scripts/stow-configs.sh']:
            result = self.run_script(script)
            self.assertEqual(result.returncode, 0, result.stderr)
            for name in ['waybar.service.d', 'hyprpaper.service.d']:
                self.assertTrue((user / name).is_dir())
                self.assertFalse((user / name).is_symlink(), f'{script} folded {name}; systemd ignores it')

    def test_multiple_bars_share_one_update_check(self):
        self.stub('checkupdates', 'echo check >> "$HOME/checks"; echo "package 1 -> 2"')
        for _ in range(2):
            result = self.run_script('configs/waybar/waybar/scripts/pacman_updates.sh')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), '1')
        self.assertEqual((self.home / 'checks').read_text().splitlines(), ['check'])

    def test_update_check_error_is_not_zero_updates(self):
        self.stub('checkupdates', 'exit 1')
        result = self.run_script('configs/waybar/waybar/scripts/pacman_updates.sh')
        self.assertNotEqual(result.returncode, 0)
        self.assertNotEqual(result.stdout.strip(), '0')

    def test_wallpaper_selection_does_not_rewrite_tracked_config(self):
        conf = self.home / '.config/hypr/hyprpaper.conf'
        conf.parent.mkdir(parents=True)
        conf.write_text('# immutable repository config\n')
        image = self.home / 'wall paper.png'
        image.write_bytes(b'fixture')
        self.stub('pgrep', 'exit 1')
        result = self.run_script('configs/hypr/hypr/scripts/set-wallpaper.sh', str(image))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(conf.read_text(), '# immutable repository config\n')
        self.assertEqual((self.home / 'state/hypr/wallpaper').resolve(), image)

    def test_weather_offline_always_emits_json(self):
        file = ROOT / 'configs/waybar/waybar/scripts/weather.py'
        spec = importlib.util.spec_from_file_location('desktop_weather', file)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with patch.object(module, 'get_location', return_value=(33.5, -7.6, 'City')), \
             patch.object(module, 'get_weather', side_effect=OSError('offline')), \
             patch('builtins.print') as output:
            module.main()
        value = json.loads(output.call_args.args[0])
        self.assertIn('unavailable', value['tooltip'].lower())
        self.assertIn('text', value)

    def test_weather_defaults_to_benguerir_without_ip_lookup(self):
        spec = importlib.util.spec_from_file_location('desktop_weather', ROOT / 'configs/waybar/waybar/scripts/weather.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with patch.dict(os.environ, self.env, clear=True):
            lat, lon, city = module.get_location()
        self.assertEqual(city, 'Benguerir')
        self.assertAlmostEqual(lat, 32.24088)
        self.assertAlmostEqual(lon, -7.95397)

    def test_weather_city_picker_persists_travel_choice(self):
        self.stub('wofi', 'echo Agadir')
        self.stub('pkill', 'exit 0')
        result = self.run_script('configs/waybar/waybar/scripts/weather.py', '--select')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.home / 'state/waybar/weather-city').read_text().strip(), 'Agadir')

    def test_weather_city_picker_cancel_preserves_choice(self):
        state = self.home / 'state/waybar/weather-city'
        state.parent.mkdir(parents=True)
        state.write_text('Casablanca\n')
        self.stub('wofi', 'exit 1')
        result = self.run_script('configs/waybar/waybar/scripts/weather.py', '--select')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(state.read_text().strip(), 'Casablanca')


if __name__ == '__main__':
    unittest.main()
