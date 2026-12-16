def isolate():
 import ctypes as c,os
 os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',DO_NOT_TRACK='1')
 lib=c.CDLL('libseccomp.so.2')
 lib.seccomp_init.restype=c.c_void_p
 ctx=c.c_void_p(lib.seccomp_init(0x7fff0000))
 if not ctx:raise RuntimeError('seccomp')
 for name in [b'connect',b'sendto',b'sendmsg',b'sendmmsg']:
  if lib.seccomp_rule_add(ctx,0x50001,lib.seccomp_syscall_resolve_name(name),0):raise RuntimeError('deny network')
 if lib.seccomp_load(ctx):raise RuntimeError('isolation failed')
 lib.seccomp_release(ctx)
 import onnxruntime
 onnxruntime.disable_telemetry_events()
