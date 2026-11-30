"""Frozen ResNet50 feature extraction; no pretrained downloads or model fitting."""
import csv
from pathlib import Path
import time

import numpy as np
from PIL import Image
import torch
from torch.utils.data import Dataset, DataLoader
from torchvision.models import resnet50
from torchvision import transforms

ROOT = Path(__file__).resolve().parents[1]


class BirdRows(Dataset):
    def __init__(self, rows):
        self.rows = rows
        self.transform = transforms.Compose([
            transforms.Resize((256, 256)), transforms.CenterCrop((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize([.485,.456,.406],[.229,.224,.225])])

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, index):
        path = ROOT/'sources/data/waterbirds'/self.rows[index]['img_filename']
        with Image.open(path) as image:
            return self.transform(image.convert('RGB'))


def extract():
    start = time.perf_counter()
    torch.manual_seed(20261130)
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    with (ROOT/'sources/data/waterbirds/metadata.csv').open(newline='') as stream:
        metadata = list(csv.DictReader(stream))
    state = torch.load(ROOT/'sources/checkpoints/waterbirds-erm-seed1.pt',
                       weights_only=True, map_location='cpu')
    model = resnet50(weights=None, num_classes=2)
    model.load_state_dict(state, strict=True)
    erm = {'coef': (state['fc.weight'][1]-state['fc.weight'][0]).tolist(),
           'intercept': float(state['fc.bias'][1]-state['fc.bias'][0])}
    model.fc = torch.nn.Identity()
    device = torch.device('mps')
    if not torch.backends.mps.is_available():
        raise RuntimeError('Sealed MPS device is unavailable; do not silently change device')
    model.to(device).eval()
    arrays = {}
    with torch.inference_mode():
        for name, code in [('val',1),('test',2)]:
            ids = [i for i,row in enumerate(metadata) if int(row['split']) == code]
            rows = [metadata[i] for i in ids]
            chunks = []
            loader = DataLoader(BirdRows(rows), batch_size=64, shuffle=False, num_workers=0)
            for batch_index, batch in enumerate(loader):
                chunks.append(model(batch.to(device)).cpu().numpy())
                if batch_index % 10 == 0:
                    print(name, batch_index*64, '/', len(rows), flush=True)
            arrays[f'{name}_x'] = np.concatenate(chunks)
            arrays[f'{name}_y'] = np.array([int(row['y']) for row in rows])
            arrays[f'{name}_g'] = np.array([2*int(row['y'])+int(row['place']) for row in rows])
            arrays[f'{name}_ids'] = np.array(ids)
    counts = np.bincount([2*int(row['y'])+int(row['place']) for row in metadata if row['split']=='0'], minlength=4)
    arrays['train_group_counts'] = counts
    for split in ['val','test']:
        assert arrays[f'{split}_x'].shape == (len(arrays[f'{split}_y']),2048)
        assert np.isfinite(arrays[f'{split}_x']).all()
    return arrays, erm, {'device':str(device),'dtype':'float32','batch_size':64,
                         'seconds':time.perf_counter()-start,'training_images_extracted':False,'deterministic_algorithms':True,'torch_seed':20261130}
