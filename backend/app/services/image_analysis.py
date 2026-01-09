import torch
import timm
from PIL import Image, ImageChops, ImageEnhance
import numpy as np
import cv2
from pathlib import Path
import torch.nn.functional as F
from torchvision import transforms

# Configuration
MODEL_NAME = "tf_efficientnet_b0_ns" 
DEVICE = "cpu"

class ImageAnalyzer:
    def __init__(self, weights_path: Path = None):
        print(f"Loading {MODEL_NAME}...")
        self.model = timm.create_model(MODEL_NAME, pretrained=True, num_classes=2)
        # self.model = None # Debugging crash
        # print("Model loading SKIPPED for debugging")
        if weights_path and weights_path.exists():
            self.model.load_state_dict(torch.load(weights_path, map_location=DEVICE))
        
        if self.model:
            self.model.to(DEVICE)
            self.model.eval()

        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])

    def analyze(self, image_path: Path):
        try:
            img = Image.open(image_path).convert("RGB")
            input_tensor = self.transform(img).unsqueeze(0).to(DEVICE)
            
            with torch.no_grad():
                output = self.model(input_tensor)
                probabilities = F.softmax(output, dim=1)
                fake_score = probabilities[0][1].item()
                
            return {
                "fake_score": fake_score,
                "confidence": max(probabilities[0]).item()
            }
        except Exception as e:
            print(f"Error analyzing image: {e}")
            return {"fake_score": 0.0, "error": str(e)}

    def generate_gradcam(self, image_path: Path, output_dir: Path) -> Path:
        """
        Generates a forensic heatmap using Error Level Analysis (ELA).
        ELA highlights differences in compression levels, useful for spotting manipulations.
        """
        try:
            filename = image_path.name
            ela_path = output_dir / f"heatmap_{filename}"
            
            # 1. Open original
            original = Image.open(image_path).convert("RGB")
            
            # 2. Save at a known quality (resaved) to a buffer or temp file
            temp_resaved = output_dir / f"temp_{filename}"
            original.save(temp_resaved, "JPEG", quality=90)
            resaved = Image.open(temp_resaved).convert("RGB")
            
            # 3. Calculate difference (ELA)
            ela_image = ImageChops.difference(original, resaved)
            
            # 4. Enhance the difference to make it visible
            extrema = ela_image.getextrema()
            max_diff = max([ex[1] for ex in extrema])
            if max_diff == 0:
                max_diff = 1
            scale = 255.0 / max_diff
            ela_image = ImageEnhance.Brightness(ela_image).enhance(scale * 10) # Amplify
            
            # 5. Convert to heatmap color scheme (Blue->Red)
            # Convert PIL to OpenCV
            ela_np = np.array(ela_image)
            ela_gray = cv2.cvtColor(ela_np, cv2.COLOR_RGB2GRAY)
            
            # Apply color map (JET: Blue=Low, Red=High)
            heatmap = cv2.applyColorMap(ela_gray, cv2.COLORMAP_JET)
            
            # 6. Save
            cv2.imwrite(str(ela_path), heatmap)
            
            # Cleanup
            if temp_resaved.exists():
                temp_resaved.unlink()
                
            return ela_path
            
        except Exception as e:
            print(f"Error generating heatmap: {e}")
            return None

analyzer = ImageAnalyzer() 
