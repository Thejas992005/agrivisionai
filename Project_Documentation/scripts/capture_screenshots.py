import os
import time

from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA_DIR = os.path.join(ROOT_DIR, "PlantVillage", "color")
SHOT_DIR = os.path.join(ROOT_DIR, "Project_Documentation", "screenshots")
os.makedirs(SHOT_DIR, exist_ok=True)

URL = "http://127.0.0.1:5000"


def get_driver():
    opts = ChromeOptions()
    opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1280,1050")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")
    return webdriver.Chrome(options=opts)


def capture_prediction(driver, image_path, upload_shot, pred_shot):
    driver.get(URL)
    wait = WebDriverWait(driver, 15)
    file_input = wait.until(EC.presence_of_element_located((By.ID, "file-input")))
    file_input.send_keys(image_path)
    wait.until(EC.visibility_of_element_located((By.ID, "preview-img")))
    time.sleep(0.5)
    if upload_shot:
        driver.save_screenshot(os.path.join(SHOT_DIR, upload_shot))

    btn = driver.find_element(By.ID, "predict-btn")
    btn.click()
    wait.until(EC.visibility_of_element_located((By.ID, "result-box")))
    time.sleep(0.5)
    driver.save_screenshot(os.path.join(SHOT_DIR, pred_shot))
    disease = driver.find_element(By.ID, "disease-name").text
    conf = driver.find_element(By.ID, "confidence-text").text
    badge = driver.find_element(By.ID, "status-badge").text
    print(f"[SHOT] {pred_shot}: {badge} | {disease} | {conf}")


def main():
    driver = get_driver()
    try:
        # 1. Homepage
        driver.get(URL)
        WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.ID, "drop-zone"))
        )
        time.sleep(0.4)
        driver.save_screenshot(os.path.join(SHOT_DIR, "01_homepage.png"))
        print("[SHOT] 01_homepage.png captured.")

        # 2 & 3. Healthy leaf upload + prediction
        healthy_dir = os.path.join(DATA_DIR, "Tomato___healthy")
        healthy_img = os.path.join(healthy_dir, sorted(os.listdir(healthy_dir))[0])
        capture_prediction(
            driver, healthy_img, "02_uploaded_leaf.png", "03_healthy_prediction.png"
        )

        # 4. Diseased leaf prediction (Early blight)
        eb_dir = os.path.join(DATA_DIR, "Tomato___Early_blight")
        eb_img = os.path.join(eb_dir, sorted(os.listdir(eb_dir))[0])
        capture_prediction(driver, eb_img, None, "04_diseased_early_blight.png")

        # 5. Diseased leaf prediction (Yellow Leaf Curl Virus)
        ylcv_dir = os.path.join(DATA_DIR, "Tomato___Tomato_Yellow_Leaf_Curl_Virus")
        ylcv_img = os.path.join(ylcv_dir, sorted(os.listdir(ylcv_dir))[0])
        capture_prediction(driver, ylcv_img, None, "05_diseased_ylcv.png")
    finally:
        driver.quit()
    print("[DONE] All screenshots saved to", SHOT_DIR)


if __name__ == "__main__":
    main()
