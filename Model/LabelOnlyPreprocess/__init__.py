"""Exact LabelOnly image normalization; model paths are package-relative."""
from pathlib import Path
import os
import numpy as np
import cv2
import torch
import torch.nn.functional as F
import torchvision.transforms as transforms
from .segmentation import segmentation
from .stn import STN
to_tensor = transforms.ToTensor()
_stn_model = None

def _get_stn_model(device):
    global _stn_model
    if _stn_model is None:
        MODEL_PATH = str(Path(__file__).parent / "weights/stn_weights.pth")
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"STN 가중치 파일이 없습니다: {MODEL_PATH}")
        model = STN(in_shape=(1, 512, 512))
        model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
        model.to(device)
        model.eval()
        _stn_model = model
    return _stn_model

def spatial_normalize(original_batch, preseg_batch):
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    stn_model = _get_stn_model(device)

    if preseg_batch.shape[-2:] != (512, 512):
        preseg_batch = F.interpolate(preseg_batch.float(), size=(512, 512), mode='nearest')

    preseg_batch = preseg_batch.to(device)
    original_batch = original_batch.to(device)

    with torch.no_grad():
        theta = stn_model(preseg_batch)

    grid = F.affine_grid(theta, original_batch.size(), align_corners=False)
    aligned_original = F.grid_sample(original_batch, grid, align_corners=False)

    return aligned_original

def _to_gray_uint8(img):
    """seg/STN 입력 규격(1채널 uint8)으로 정리.

    NPZ 로드 경로는 .tolist() → np.array 왕복을 거치며 int32가 되고, DICOM/PNG
    경로는 이미 uint8 2D다. 3채널이 들어오는 경우도 대비해 흑백으로 낮춘다.
    """
    arr = np.asarray(img)
    if arr.dtype != np.uint8:
        if arr.dtype.kind == "f" and float(arr.max()) <= 1.5:
            arr = arr * 255.0
        arr = np.clip(arr, 0, 255).astype(np.uint8)
    if arr.ndim == 3:
        arr = arr[:, :, 0] if arr.shape[2] == 1 else cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    return arr

def normalize_images(images):
    """1024 흑백 이미지 리스트 → GUNet 분할 + STN 정렬한 512 2D 배열 리스트.

    GUNet은 1채널 1024 고정 입력, STN은 1채널 512 입력이다.
    """
    seg_inputs, nrm_inputs = [], []
    for img in images:
        gray = _to_gray_uint8(img)
        seg_inputs.append(to_tensor(preprocess(gray)))
        nrm_inputs.append(to_tensor(preprocess_(gray)))

    img_seg_list = torch.stack(seg_inputs).float()   # [N, 1, 1024, 1024]
    img_nrm_list = torch.stack(nrm_inputs).float()   # [N, 1, 512, 512]

    mask_tensor = segmentation(img_seg_list).unsqueeze(1)          # [N, 1, 1024, 1024]
    img_list_tensor = spatial_normalize(img_nrm_list, mask_tensor)  # [N, 1, 512, 512]
    img_list_np = img_list_tensor.cpu().numpy()

    return [img_list_np[i, 0] for i in range(len(img_list_np))]

def preprocess(input_img):
    img = np.array(input_img, dtype=np.uint8)
    h, w = img.shape[:2]
    if h != 1024 or w != 1024:
        img = cv2.resize(img, (1024, 1024))
    return img

def preprocess_(input_img):
    img = np.array(input_img, dtype=np.uint8)
    h, w = img.shape[:2]
    if h != 512 or w != 512:
        img = cv2.resize(img, (512, 512), interpolation=cv2.INTER_CUBIC)
    return img
