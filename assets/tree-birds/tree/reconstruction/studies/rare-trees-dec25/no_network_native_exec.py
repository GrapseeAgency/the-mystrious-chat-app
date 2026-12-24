"""Run a trusted native author with an explicit kernel network-denial filter."""
import ctypes
import ctypes.util
import errno
import os
import resource
import sys
libname = ctypes.util.find_library("seccomp")
if not libname:
    raise SystemExit("libseccomp missing: refuse to start native Blender")
libc = ctypes.CDLL(None, use_errno=True)
if libc.prctl(38, 1, 0, 0, 0):
    raise SystemExit(f"PR_SET_NO_NEW_PRIVS failed: {ctypes.get_errno()}")
sec = ctypes.CDLL(libname, use_errno=True)
sec.seccomp_init.argtypes = (ctypes.c_uint32,)
sec.seccomp_init.restype = ctypes.c_void_p
sec.seccomp_syscall_resolve_name.argtypes = (ctypes.c_char_p,)
sec.seccomp_syscall_resolve_name.restype = ctypes.c_int
sec.seccomp_rule_add.argtypes = (ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint)
sec.seccomp_load.argtypes = (ctypes.c_void_p,)
sec.seccomp_release.argtypes = (ctypes.c_void_p,)
ctx = sec.seccomp_init(0x7fff0000)
if not ctx:
    raise SystemExit("Could not allocate seccomp filter")
for name in ("socket", "socketpair", "socketcall", "connect", "bind", "listen", "accept", "accept4", "recvfrom",
             "recvmsg", "recvmmsg", "sendto", "sendmsg", "sendmmsg", "io_uring_setup", "io_uring_enter",
             "io_uring_register", "ptrace", "bpf"):
    n = sec.seccomp_syscall_resolve_name(name.encode("ascii"))
    if n >= 0 and sec.seccomp_rule_add(ctx, 0x00050000 | errno.EPERM, n, 0):
        raise SystemExit(f"Failed to block {name}; refusing native launch")
if sec.seccomp_load(ctx):
    raise SystemExit("Failed to load seccomp: refuse to start native Blender")
sec.seccomp_release(ctx)
resource.setrlimit(resource.RLIMIT_AS, (7*1024**3, 7*1024**3))
resource.setrlimit(resource.RLIMIT_CPU, (280, 300))
resource.setrlimit(resource.RLIMIT_FSIZE, (512*1024**2, 512*1024**2))
resource.setrlimit(resource.RLIMIT_NOFILE, (512, 512))
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
# Keep only managed tool stdio. The outer wrapper continues to hold its own lock.
os.closerange(3, 512)
program = sys.argv[1]
if program != "/usr/bin/blender":
    raise SystemExit("Unexpected executable")
os.execve(program, sys.argv[1:], {k:v for k,v in os.environ.items() if
          k in {"PATH","HOME","TMPDIR","LANG","LC_ALL","OMP_NUM_THREADS","OPENBLAS_NUM_THREADS",
                "MKL_NUM_THREADS","SDL_AUDIODRIVER","BLENDER_USER_CONFIG","XDG_CACHE_HOME"}})
