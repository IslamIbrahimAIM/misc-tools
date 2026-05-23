#!/usr/bin/env python3

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
new_dir = BASE_DIR / "testing"
Path.mkdir(new_dir, parents=True, exist_ok=True)

with open(new_dir / "text.txt", "w") as file:
    file.write("testing code")
    
with open(new_dir / "text2.txt", "w") as file:
    file.write("testing code")    


from zipfile import ZipFile

with ZipFile("zip-test.zip", mode='w') as zip:
    for i in new_dir.iterdir():
        zip.write(i, arcname=i.name)


with ZipFile("zip-test.zip", mode="r") as zip:
    # print(zip.infolist())
    zip.extractall()
    
    

import shutil

for i in BASE_DIR.iterdir():
    if i.is_dir() and i.name == "Users":
        print(i.name)
        shutil.rmtree(i)
        
    if i.is_file() and i.suffix == ".zip":
        i.unlink()
        
import csv

with open("test.csv", "w") as file:
    writer = csv.writer(file, delimiter=";")
    writer.writerow(["user", "name", "age"])
    writer.writerow(["islam", "best", 39])
    writer.writerow(["leo", "best", 39])
    writer.writerow(["bele", "best", 39])
    
def read_csv():    
    with open("test.csv", "r") as file:
        reader = csv.DictReader(file, delimiter=";")
        for i, x in enumerate(reader):
            print(i, x["user"])
        
import datetime

f = datetime.date(2222, 9, 28)

print(f.day)
        
t = datetime.timezone(datetime.timedelta(hours=0))
print(t)

n = datetime.datetime.now().astimezone()
print(n)

c = n + datetime.timedelta(hours=3)
print(c)

import timeit

# csv_time = timeit.timeit(lambda: read_csv(), number=1000)
# print(csv_time)

import random
x = 42
# random.seed(x)
list_ = [2,3,4]

print("this is using random uniform".title(),random.uniform(random.random(), random.randint(1, 5)))

print(random.randrange(1, 100))

print(''.join(map(str,(random.choices([1,2,3,4,5,6,7,8], k=2)))))

import secrets

print(secrets.token_urlsafe(x))

# OTP
import string

def generate_otp(n: int):
    digits = string.digits + string.ascii_letters + string.punctuation
    passpword = "".join(secrets.choice(digits) for _ in range(n))
    return passpword.upper()

def req(n:int):
    password = generate_otp(n)
    if not any(c.islower() for c in password):
        print("fail", password)
    return password

print(req(6))

import math

print(math.e)