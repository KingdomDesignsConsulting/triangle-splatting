"""Reference image follows production loadCam resolution 2 and PILtoTorch."""
def expected(path):
    from PIL import Image
    import numpy as np
    import torch
    with Image.open(path) as image:
        if image.mode!='RGB' or image.size!=(1559,1039):
            raise ValueError('Unexpected camera image')
        return (torch.from_numpy(np.array(image.resize((780,520))))/255.).permute(2,0,1).contiguous()

def fingerprint(value):
    import hashlib
    cpu=value.detach().cpu().contiguous()
    return dict(dtype=str(value.dtype),shape=list(value.shape),sha256=hashlib.sha256(cpu.numpy().tobytes()).hexdigest())

def observed_adjustment(original,targets):
    def observe(base,signed,image,target,mode):
        targets.append(fingerprint(target))
        return original(base,signed,image,target,mode)
    return observe
