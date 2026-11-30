#!/usr/bin/env python3
"""
Gimkit Bot – automatic login, join a game, and answer questions using a pre‑loaded answer key.

Usage:
    python gimkit_bot.py --email you@example.com --password MyPass \
        --game-code ABCD1234 --answers answers.json
"""

import argparse
import json
import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager


def load_answers(path: Path) -> dict:
    """Load a JSON file that maps question text → answer text."""
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def build_driver(headless: bool = False) -> webdriver.Chrome:
    chrome_options = Options()
    if headless:
        chrome_options.add_argument("--headless")
    # optional: disable logging noise
    chrome_options.add_argument("--log-level=3")
    driver = webdriver.Chrome(
        service=ChromeService(ChromeDriverManager().install()),
        options=chrome_options,
    )
    driver.maximize_window()
    return driver


def login(driver: webdriver.Chrome, email: str, password: str) -> None:
    driver.get("https://www.gimkit.com/login")
    # Wait for page to load
    time.sleep(3)

    # Fill email
    driver.find_element(By.NAME, "email").send_keys(email)
    # Fill password
    driver.find_element(By.NAME, "password").send_keys(password)
    # Submit
    driver.find_element(By.XPATH, "//button[contains(., 'Log In')]").click()

    # Wait for login to complete
    time.sleep(5)


def join_game(driver: webdriver.Chrome, game_code: str) -> None:
    driver.get("https://www.gimkit.com/join")
    time.sleep(3)

    driver.find_element(By.NAME, "joinCode").send_keys(game_code)
    driver.find_element(By.XPATH, "//button[contains(., 'Join Game')]").click()
    time.sleep(5)


def answer_questions(driver: webdriver.Chrome, answer_key: dict) -> None:
    """
    Loop through the questions that appear in the game.
    The bot looks for the question text, matches it against the answer_key,
    and clicks the correct answer button.
    """
    while True:
        # Wait for a question to appear
        time.sleep(2)

        # Grab the question element – adjust the selector if Gimkit changes its UI
        try:
            question_elem
