# 🚀 VM Management Dashboard

![Django](https://img.shields.io/badge/Django-4.x-green)
![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Proxmox](https://img.shields.io/badge/Proxmox-API-orange)
![License](https://img.shields.io/badge/License-MIT-lightgrey)
![Status](https://img.shields.io/badge/Status-Active-success)

---

## 📘 Overview

The **VM Management Dashboard** is a Django-based web application that allows users to manage virtual machines through a Proxmox environment.

It provides a simple and efficient interface to perform VM lifecycle operations such as creation, monitoring, and control.

---

## ✨ Features

- 📊 **Dashboard Overview**
  - Total VMs  
  - Running VMs  
  - Stopped VMs  

- ⚙️ **VM Management**
  - Create Virtual Machines  
  - Start VMs  
  - Stop VMs  

- 🧩 **Clean Architecture**
  - Modular design  
  - Easy Proxmox API integration  

---

## 🏗️ Architecture

```
Django Application
        ↓
Proxmox API (proxmoxer)
        ↓
Proxmox Virtualization Server
```

---

## 🛠️ Tech Stack

- **Backend:** Django (Python)  
- **API Integration:** proxmoxer  
- **Frontend:** HTML, CSS (Django Templates)  
- **Database:** SQLite  

---

## ⚙️ Configuration

Update your `settings.py`:

```python
PROXMOX_HOST = "your-host"
PROXMOX_USER = "your-user"
PROXMOX_PASSWORD = "your-password"
PROXMOX_PORT = "8006"
PROXMOX_NODE = "pve"
PROXMOX_VERIFY_SSL = "false"
```

---

## 🚀 Getting Started

### 1️⃣ Clone Repository

```bash
git clone https://github.com/Sp00fyBoi/proxmox-dashboard.git
cd proxmox-dashboard-main
```

### 2️⃣ Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate   # Linux / Mac
venv\Scripts\activate      # Windows
```

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Run Migrations

```bash
python manage.py migrate
```

### 5️⃣ Start Server

```bash
python manage.py runserver
```

---

## 📸 Screenshots

_Add your screenshots here_

---

## 🔮 Future Enhancements

- 🗑️ Delete VM  
- 📊 Resource Monitoring (CPU / RAM)  
- 📄 VM Details Page  
- 🔐 Authentication & Roles  
- 🌐 REST API Support  
- 📱 Frontend (React / Flutter)  

---

## 📄 License

This project is licensed under the **MIT License**

---

## 👨‍💻 Author

**Thanseer Hishak**

**Sriganesh J**
