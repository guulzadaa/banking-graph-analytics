"""Run against local live Angular/FastAPI/PostgreSQL. Requires selenium and Chrome."""
from pathlib import Path
from uuid import uuid4
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

root=Path(__file__).resolve().parents[2]
driver=webdriver.Chrome()
wait=WebDriverWait(driver,15)
def button(label):
    wait.until(EC.element_to_be_clickable((By.XPATH,f"//button[normalize-space()='{label}']"))).click()
def field(name,value):
    x=wait.until(EC.visibility_of_element_located((By.NAME,name))); x.clear(); x.send_keys(value)
def text(value):
    wait.until(lambda d:value in d.find_element(By.TAG_NAME,'body').text)
def nav(label):
    wait.until(EC.element_to_be_clickable((By.LINK_TEXT,label))).click()
try:
    driver.get('http://localhost:4200')
    button('Create an account');field('name','MTR Browser Test');field('email',f'mtr-{uuid4().hex}@example.test');field('password','Example123!');button('Register')
    text('Your financial overview');nav('Accounts & wallets');field('accountName','E2E wallet');button('Add account');text('Account added.')
    nav('Transactions');button('Add transaction');field('description','E2E groceries');field('txCategory','Food');field('amount','3500.25');button('Save transaction');text('E2E groceries')
    field('q','E2E groceries');Select(driver.find_element(By.NAME,'filterCurrency')).select_by_visible_text('KZT');Select(driver.find_element(By.NAME,'filterDirection')).select_by_value('out');button('Apply filters');text('1 transactions')
    button('Edit');field('amount','123.45');button('Save transaction');text('123.45 KZT');button('Delete');wait.until(EC.alert_is_present()).accept();text('0 transactions')
    nav('Statement imports');driver.find_element(By.NAME,'pdf').send_keys(str(root/'backend/tests/fixtures/valid.pdf'));button('Validate PDF');text('No records saved.')
    driver.find_element(By.NAME,'pdf').send_keys(str(root/'backend/tests/fixtures/unsupported.pdf'));button('Validate PDF');wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR,'[role=alert]')))
    button('Log out');text('Welcome back');print('PASS: browser registration, accounts, CRUD, combined filters, PDF preview/rejection and logout.')
finally:
    driver.quit()
