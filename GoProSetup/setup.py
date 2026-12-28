#!/usr/bin/env python3
"""Makes the HERO camera and the car mounts for ViceCityGoPros out of our own shapes and one small camera in your own copy of
the game, whose materials they borrow. The game's files are only read. It can be run again at any time.

setup.py [game folder]              puts the models into mods/stream/addon of the folder that holds GoProSetup
setup.py [game folder] --out FOLDER only makes them, in FOLDER
"""
import argparse
import os
import platform
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
RUNNER = os.path.dirname(HERE)  # the folder that holds vodka.exe
sys.path.insert(0, os.path.join(HERE, 'stream-prop'))
import map_types  # noqa: E402
from mesh import read_obj  # noqa: E402

EXE, LEVELS = 'game_scarlett_master.exe', 'levels.rpf'
ELECTRONICS = 'levels/americas/props/electronics/'
# archive in levels.rpf, file in it, its resource flags in GTA VI 1.0.2.1
CAMERA = (ELECTRONICS + 'am_electronics.rpf', 'prop_am_camera_action_01a.zdr', (0x00005DAB, 0x00011D71))
TYPES = (ELECTRONICS + 'am_electronics_metadata.rpf', 'am_electronics.ztyp', (0x000B0000, 0x00000003))
PIECES = ('hero', 'cup', 'foot', 'arm', 'leg', 'pole', 'boom')
HERO_LOOK = ['--palette', 'body=0,3', 'dark=4,1', 'rim=1,1', 'screen=0,2', 'light=4,4', 'mount=0,3', '--textured', 'glass@1']
MOUNT_LOOK = ['--palette', 'body=0,3', 'dark=4,1', 'rim=1,1', 'mount=0,3', 'blue=3,2']
INI = '''; For ViceCityGoPros: only the models in mods/stream are loaded, nothing else in mods is looked at.
[vfs]
enabled = false
enable_stream_overrides = true
stream_dir = mods/stream
'''


class Problem(Exception):
    pass


def is_game(path):
    return all(os.path.isfile(os.path.join(path, f)) for f in (EXE, LEVELS))


def look_around():
    """The game next to the runner, or a folder or two above it."""
    at = RUNNER
    for _ in range(4):
        try:
            near = [at] + sorted(e.path for e in os.scandir(at) if e.is_dir())
        except OSError:
            near = [at]
        for path in near:
            if is_game(path):
                return path
        if os.path.dirname(at) == at:
            break
        at = os.path.dirname(at)
    return None


def game_folder(given):
    if given:
        given = given.strip().strip('"\'')
        if is_game(given):
            return given
        raise Problem(f'{given} is not the game folder: {EXE} and {LEVELS} have to be in it.')
    found = look_around()
    if found:
        return found
    print(f'Where is your GTA VI folder? It is the one with {EXE} and {LEVELS} in it.')
    for _ in range(5):
        try:
            path = input('Paste the folder here and press Enter: ').strip().strip('"\'')
        except EOFError:
            break
        if path and is_game(path):
            return path
        print(f'{EXE} and {LEVELS} are not both in there.')
    raise Problem('No game folder, so nothing was made.')


def vicerpf(tmp):
    """The reader for the game's archives, unpacked for this run only."""
    if platform.machine().lower() not in ('amd64', 'x86_64') or sys.platform not in ('win32', 'linux'):
        raise Problem('This needs 64-bit Windows or Linux on an Intel or AMD processor.')
    part = 'win_amd64' if sys.platform == 'win32' else 'manylinux'
    folder = os.path.join(HERE, 'vicerpf')
    wheel = [f for f in os.listdir(folder) if f.endswith('.whl') and part in f][0]
    with zipfile.ZipFile(os.path.join(folder, wheel)) as z:
        z.extractall(os.path.join(tmp, 'vicerpf'))
    sys.path.insert(0, os.path.join(tmp, 'vicerpf'))
    import vicerpf
    return vicerpf


def read(levels, source):
    """One file out of the game, without a resource header, checked against the size its flags say."""
    archive, name, flags = source
    data = levels.open(archive).read(name)
    if data[:4] == b'RSC8':
        if struct.unpack_from('<2I', data, 8) != flags:
            raise Problem(f'{name} is not the one of GTA VI 1.0.2.1.')
        data = data[16:]
    if len(data) != (flags[0] & 0x7FFFFFF0) + (flags[1] & 0xFFFFFFF0):
        raise Problem(f'{name} is not the one of GTA VI 1.0.2.1.')
    return data


def check(path):
    data = open(path, 'rb').read()
    if len(data) < 16 or data[:4] != b'RSC8':
        raise Problem(f'{os.path.basename(path)} came out damaged.')
    system, graphics = struct.unpack_from('<2I', data, 8)
    if len(data) - 16 != (system & 0x7FFFFFF0) + (graphics & 0xFFFFFFF0):
        raise Problem(f'{os.path.basename(path)} came out damaged.')
    return data[16:]


def fit_bounds(path, name, obj):
    """The archetype starts as the small camera's, size included. A pole of a metre would vanish as soon as its foot is out of
    the picture, so it gets the size of its own model."""
    m = map_types.Meta(check(path))
    _, items = map_types._archetypes(m)
    at = m.where(map_types._find(m, items, name))
    lo, hi = read_obj(obj).bounds()
    mid = [(a + b) / 2 for a, b in zip(lo, hi)]
    radius = sum((b - a) ** 2 for a, b in zip(lo, hi)) ** 0.5 / 2
    for field, value in (('bbMin', lo), ('bbMax', hi), ('bsCentre', mid)):
        struct.pack_into('<3f', m.s, at + m.field('CBaseArchetypeDef', field), *value)
    struct.pack_into('<f', m.s, at + m.field('CBaseArchetypeDef', 'bsRadius'), radius)
    with open(path, 'wb') as f:
        f.write(map_types.resource(bytes(m.s), *TYPES[2]))


def make(tmp, camera, types):
    """All models, in tmp/addon."""
    dr, typ = os.path.join(tmp, 'camera.#dr'), os.path.join(tmp, 'am_electronics.#typ')
    for path, data in ((dr, camera), (typ, types)):
        with open(path, 'wb') as f:
            f.write(data)
    made = []
    for n, piece in enumerate(PIECES, 1):
        print(f'  {n} of {len(PIECES)}: {piece}', flush=True)
        name = 'bikelife_gopro_' + piece
        obj = os.path.join(HERE, 'models', piece)
        ran = subprocess.run([sys.executable, '-I', '-B', os.path.join(HERE, 'stream-prop', 'stream_prop.py'), '--obj', obj + '.obj',
                              '--lod-obj', obj + '_far.obj', '--name', name, '--out', tmp, '--donor-dr', dr, '--donor-typ', typ,
                              '--dr-flags', '%d,%d' % CAMERA[2], '--typ-flags', '%d,%d' % TYPES[2],
                              *(HERO_LOOK if piece == 'hero' else MOUNT_LOOK)], capture_output=True, text=True, errors='replace')
        if ran.returncode != 0:
            raise Problem(f'The {piece} could not be made:\n{ran.stdout}{ran.stderr}')
        files = [os.path.join(tmp, 'addon', name + ext) for ext in ('.zdr', '.ztyp')]
        if piece != 'hero':
            fit_bounds(files[1], name, obj + '.obj')
        for path in files:
            check(path)
        made += files
    return made


def put(made, out):
    """All of them or none: first next to their place, then into it."""
    os.makedirs(out, exist_ok=True)
    new = []
    try:
        for path in made:
            to = os.path.join(out, os.path.basename(path))
            shutil.copyfile(path, to + '.new')
            new.append(to)
        for to in new:
            os.replace(to + '.new', to)
    except OSError as e:
        for to in new:
            if os.path.exists(to + '.new'):
                os.remove(to + '.new')
        raise Problem(f'Could not write the models ({e}). Is the game still open? Close it and run this again.')


def loader():
    """What loads the models. Gives what is left for the player to do."""
    ini = os.path.join(RUNNER, 'vise-vfs.ini')
    if not os.path.exists(ini):
        with open(ini, 'w', newline='\n') as f:
            f.write(INI)
    elif 'enable_stream_overrides=false' in open(ini, errors='replace').read().replace(' ', '').lower():
        return ['In vise-vfs.ini, set enable_stream_overrides = true, or the game will not load the models.']
    if not os.path.isfile(os.path.join(RUNNER, 'plugins', 'vise-vfs.asi')):
        return ['Copy vise-vfs.asi from VISE 1.0.1 into the plugins folder, or the game will not load the models.']
    return []


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('game', nargs='?')
    ap.add_argument('--out')
    a = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix='ViceCityGoPros-')
    try:
        if not a.out and not os.path.isdir(os.path.join(RUNNER, 'plugins')):
            raise Problem('The GoProSetup folder has to be in the folder that holds vodka.exe. Extract the whole zip there.')
        game = game_folder(a.game)
        print(f'Game: {game}\nReading the small camera (your game files are only read)...', flush=True)
        levels = vicerpf(tmp).Archive(os.path.join(game, LEVELS), os.path.join(game, EXE))
        camera, types = read(levels, CAMERA), read(levels, TYPES)
        print('Making the models...', flush=True)
        put(make(tmp, camera, types), a.out or os.path.join(RUNNER, 'mods', 'stream', 'addon'))
        left = [] if a.out else loader()
    except (Problem, Exception) as e:  # whatever it is, say that it didn't work
        print(f'\nIT DID NOT WORK. {e if isinstance(e, Problem) else type(e).__name__ + ": " + str(e)}')
        if not a.out:
            print("The mod still works on your helmet, with the game's own small camera. The car mounts need this setup.")
        return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if left:
        print('\nThe models are made. ONE THING IS LEFT:\n' + left[0])
        return 2
    print('\nIT WORKED. The HERO camera and the car mounts are ready' + (f' in {a.out}.' if a.out else '. Start the game.'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
