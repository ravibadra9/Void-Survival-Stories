"""One 3D frame, to see whether this computer can make the 3D shots. usage: python gpu_test.py"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    import torch
    from PIL import Image
except ImportError as e:
    sys.exit(f"MISSING: {e.name}. Install PyTorch with CUDA, numpy and pillow.")
if not torch.cuda.is_available():
    sys.exit("NO NVIDIA GPU found by PyTorch: 3D shots cannot be made here.")
import r3d
from cams import cam_for

out = os.path.join(HERE, "..", "..", "build")
os.makedirs(out, exist_ok=True)
out = os.path.abspath(os.path.join(out, "gpu_test.png"))
start = time.time()
scene, camera = cam_for("stack", 2, 2.0, 4.0, 8.0)
Image.fromarray(r3d.render(scene, camera)).save(out)
print(f"OK: {torch.cuda.get_device_name(0)}, one frame in {time.time() - start:.1f} s")
print(out)
