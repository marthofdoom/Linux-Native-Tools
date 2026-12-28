"""Where the tools in this folder find game files. No path is built in: set the variables, or the tool says which one is missing.

  ADDRLIB_AE          Address Library file of 1.6.1170: .../versionlib-1-6-1170-0.bin (not -0-1.bin)
  ADDRLIB_SE          Address Library file of 1.5.97: .../version-1-5-97-0.bin
  ADDRLIB_DIR         folder with all versionlib-1-6-*.bin files (default: the folder of ADDRLIB_AE)
  RTTI_BINARIES_DIR   folder with <version>/SkyrimSE.unpacked.exe or <version>/SkyrimSE.exe
  RTTI_EXE            one exe, wins over RTTI_BINARIES_DIR where a tool needs only one
  COMMONLIB_FORK_DIR  checkout of github.com/marthofdoom/CommonLibSSE-NG
  MFO_DIR, APMF_DIR   checkouts of github.com/marthofdoom/MFO and /APMF

Game files and Address Library files are copyrighted: keep them outside every repository.
"""
import os, sys


def need(var, what):
    """The value of an environment variable that must name an existing path; ends the program with a clear message otherwise."""
    v = os.environ.get(var)
    if not v:
        sys.exit('%s is not set. It must name %s. See tools/lnt_env.py.' % (var, what))
    v = os.path.expanduser(v)
    if not os.path.exists(v):
        sys.exit('%s=%s does not exist. It must name %s.' % (var, v, what))
    return v


def addrlib_ae(): return need('ADDRLIB_AE', 'the 1.6.1170 Address Library file (versionlib-1-6-1170-0.bin)')
def addrlib_se(): return need('ADDRLIB_SE', 'the 1.5.97 Address Library file (version-1-5-97-0.bin)')
def addrlib_dir(): return need('ADDRLIB_DIR', 'the folder with the versionlib-1-6-*.bin files') if os.environ.get('ADDRLIB_DIR') else os.path.dirname(addrlib_ae())
def fork_dir(): return need('COMMONLIB_FORK_DIR', 'a checkout of the CommonLibSSE-NG fork')
def mfo_dir(): return need('MFO_DIR', 'a checkout of MFO')
def apmf_dir(): return need('APMF_DIR', 'a checkout of APMF')


def game_exe(version, single=False, packed_ok=False):
    """Exe of one game version. packed_ok: take SkyrimSE.exe when there is no unpacked copy (enough for .rdata: vtables, RTTI, strings)."""
    if single and os.environ.get('RTTI_EXE'):
        return need('RTTI_EXE', 'a SkyrimSE exe')
    d = os.path.join(need('RTTI_BINARIES_DIR', 'a folder with <version>/SkyrimSE.unpacked.exe'), version)
    # 1.7.104 and the GOG build are not encrypted, so their plain exe is as good as an unpacked one
    names = ['SkyrimSE.unpacked.exe'] + (['SkyrimSE.exe'] if packed_ok or version in ('1.7.104', '1.6.1179') else [])
    for n in names:
        if os.path.exists(os.path.join(d, n)): return os.path.join(d, n)
    sys.exit('no %s in %s (RTTI_BINARIES_DIR). Make it with tools/steamstub-rtti/unpack_steamstub.py.' % (' or '.join(names), d))
