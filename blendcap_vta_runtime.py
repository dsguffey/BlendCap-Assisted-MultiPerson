"""Find setup-owned runtime and engine state from the installed profile."""
import json
import os
from pathlib import Path

if __package__:
    from .vta_protocol.runtime import resolve, RuntimeConfigurationError
else:
    from vta_protocol.runtime import resolve, RuntimeConfigurationError

PROFILE_FILE = 'studiofree-install-profile.json'
PRODUCTION = 'production'
INTERNAL_TEST = 'internal-test'
INTERNAL_TEST_NAME = 'StudioFree MoCap INTERNAL TEST ONLY'
DATA_DIRECTORIES = {PRODUCTION: 'VTA', INTERNAL_TEST: 'VTA-InternalTest'}
CHARACTER_TEMPLATE_DIRECTORY = Path('Customer-Documents', 'Character Templates')
NATIVE_SKELETON_FILE = 'StudioFree_Native_Skeleton.blend'


def profile_marker(profile):
    return (json.dumps({'schema': 1, 'channel': profile}) + '\n').encode('utf-8')


def installed_profile(root=None):
    root = Path(__file__).parent if root is None else root
    path = root / PROFILE_FILE
    try:
        try:
            with path.open('rb') as stream:
                marker = stream.read(128)
        except FileNotFoundError:
            marker = None
        if marker == profile_marker(INTERNAL_TEST):
            return INTERNAL_TEST
        manifest = root / 'blender_manifest.toml'
        if manifest.is_file() and INTERNAL_TEST_NAME in manifest.read_text(encoding='utf-8'):
            raise RuntimeConfigurationError('RUNTIME_INVALID', 'StudioFree internal install profile is missing or invalid. Run setup/repair.')
        if marker is None or marker == profile_marker(PRODUCTION):
            return None if marker is None else PRODUCTION
    except OSError as exc:
        raise RuntimeConfigurationError('RUNTIME_INVALID', 'StudioFree install profile is unreadable. Run setup/repair.') from exc
    raise RuntimeConfigurationError('RUNTIME_INVALID', 'StudioFree install profile is invalid. Run setup/repair.')


def managed_data_root(profile, environ=None):
    env = os.environ if environ is None else environ
    local = Path(env.get('LOCALAPPDATA', ''))
    if not local.is_absolute():
        raise RuntimeConfigurationError('RUNTIME_MISSING', 'StudioFree cannot locate local application data.')
    return local / DATA_DIRECTORIES[profile]


def engine_local_appdata(data_root, profile):
    # The compiled engine appends VTA to LOCALAPPDATA when opening its DPAPI store.
    if profile == INTERNAL_TEST:
        return data_root / 'engine-state'
    return data_root.parent


def _configuration_path(profile, explicit, env):
    if profile is not None:
        return managed_data_root(profile, env) / 'config' / 'runtime.json'
    value = explicit or env.get('VTA_RUNTIME_CONFIG')
    if value:
        return Path(value)
    return managed_data_root(PRODUCTION, env) / 'config' / 'runtime.json'


def configuration_path(explicit=None, *, environ=None):
    return _configuration_path(installed_profile(), explicit, os.environ if environ is None else environ)


def load_runtime(explicit=None, *, environ=None):
    profile = installed_profile()
    path = _configuration_path(profile, explicit, os.environ if environ is None else environ)
    try:
        if path.stat().st_size > 32768:
            raise ValueError('oversized configuration')
        value = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise RuntimeConfigurationError('RUNTIME_MISSING', 'MoCap runtime configuration is missing or invalid. Run setup/repair.') from exc
    runtime = resolve(value)
    if profile is not None and (runtime['execution_mode'] != 'compiled' or
            runtime['public_root'] != Path(__file__).resolve().parent):
        raise RuntimeConfigurationError('RUNTIME_INVALID', 'StudioFree runtime does not match this installed extension. Run setup/repair.')
    return runtime


def default_roots(environ=None):return (load_runtime(environ=environ)['engine_root'],)
