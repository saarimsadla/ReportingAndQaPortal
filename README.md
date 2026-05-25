# 🐳 Dockerized BI Portal & QA System Architecture

**Repository:** [https://github.com/saarimsadla/ReportingAndQaPortal](https://github.com/saarimsadla/ReportingAndQaPortal)

The **Dockerized Reporting and QA Portal** project is a comprehensive environment containing a web portal along with fully containerized MySQL and MongoDB database instances. This architecture allows for rapid local deployment of the BI Portal with all required data dependencies safely managed.

---

## 🚀 Project Overview

This project provides a straightforward, containerized architecture that orchestrates the frontend portal, a relational MySQL database, and a NoSQL MongoDB instance using Docker Compose. 

**Key Capabilities**

* Seamless integration between the Web Portal and backend databases (MySQL & MongoDB).
* Containerized local instances of both MySQL and MongoDB tailored specifically for the project.
* Automated data initialization and restoration scripts on container startup.
* Isolated environment configurations utilizing Docker volumes and custom ports.

**Core Responsibilities Implemented**

* Containerizing web applications and microservices using Docker.
* Orchestrating multi-database communication.
* Automated database seeding using `mysql-init.sh`, `mongo-init.sh`, and Python restoration scripts.
* Managing persistent volumes while keeping large data dumps out of version control.

---

## 🧠 System Architecture

### 🗄️ Services Flow

The environment is built using Docker Compose and consists of three primary services:

1. **`portal`**: 
   - A web server container serving the application from the `./PORTAL` directory.
   - Accessible on host port `8080`.
   - Depends on both database containers (`mysql_db` and `mongo_db`) to be running.
   
2. **`mysql_db`**: 
   - A MySQL container instance built from `./DBS/mysql`.
   - Accessible on host port `3308`.
   - Runs database initialization scripts from `./DBS/init/` to automatically restore schemas and data from local dumps.

3. **`mongo_db`**: 
   - A MongoDB container instance built from `./DBS/mongo`.
   - Accessible on host port `27019`.
   - Runs database initialization scripts from `./DBS/init/` to automatically restore collections and data.

---

## 🛠️ Technology Stack

**Primary Technologies**

* **Docker & Docker Compose** — Application containerization and multi-service orchestration.
* **PHP & HTML/JS** — Web portal frontend and backend functionality.
* **MySQL** — Relational database for structured operational reporting data.
* **MongoDB** — NoSQL database for metadata, QA sampling, and authorization data.
* **Python / Bash** — Database initialization and restore scripts (`mysql_restore.py`, `mongo_restore.py`, etc.).

---

## 📁 Repository Structure

```text
ReportingAndQaPortal/
├── docker-compose.yml      # Orchestrates Portal, MySQL, and Mongo services
├── README.md               # Project documentation
├── PORTAL/                 # Portal web application source code
│   ├── Dockerfile          # Portal container instructions
│   └── configs/            # Portal configuration files
└── DBS/                    # Database configurations and initialization
    ├── mongo/              # MongoDB Dockerfile and configs
    ├── mysql/              # MySQL Dockerfile and configs
    ├── init/               # Bash and Python data restoration scripts
    ├── mgDat/              # Target folder for MongoDB dumps (.gitkeep)
    └── msql_dat/           # Target folder for MySQL dumps (.gitkeep)
```

---

## ⚙️ Getting Started

### Prerequisites

* Docker and Docker Compose installed on your host machine.
* Access to the project's data dumps via Google Drive.

### 📥 Downloading the Data

> [!IMPORTANT]
> **Data Not Included in Repository:** To prevent committing massive files to version control, the database dumps are **not** available in the `mgDat` and `msql_dat` folders by default.

1. Download the required MongoDB and MySQL data dumps from the external Google Drive:
   **[Download Database Dumps Here](https://drive.google.com/drive/folders/1YPsJH5mAT1Ve5-JwDgZQ0ymBr0zzAM_X?usp=sharing)**
2. Extract and place the MongoDB data dumps inside `./DBS/mgDat/`.
3. Extract and place the MySQL SQL dumps inside `./DBS/msql_dat/db_dumps/`.

### 🚀 Setup & Deployment

1. **Clone the repository**
   ```bash
   git clone https://github.com/saarimsadla/ReportingAndQaPortal.git
   cd ReportingAndQaPortal
   ```

2. **Bring the environment up**
   Run the following command to build the images and start the containers in detached mode:
   ```bash
   docker-compose up -d --build
   ```

3. **Wait for Data Initialization**
   > [!WARNING]
   > The database initialization scripts will begin restoring the data from the dumps automatically. **Please wait approximately 5 to 10 minutes** before attempting to use the portal. 
   
   You can monitor the data restoration progress by checking the container logs:
   ```bash
   docker-compose logs -f mysql_db
   docker-compose logs -f mongo_db
   ```

### 🧪 Testing the Portal

Once the databases are fully initialized, the web portal will be accessible at:
```text
http://localhost:8080
```

---

## 🔒 Database Connection Details

For debugging or direct connections using a client (e.g., DBeaver, MySQL Workbench, MongoDB Compass), use the following credentials which are configured via the Docker environment:

### MySQL Database
* **Host:** `localhost` (or `mysql_db` within the Docker network)
* **Port:** `3308`
* **Username:** `root`
* **Password:** `root`

### MongoDB Database
* **Host:** `localhost` (or `mongo_db` within the Docker network)
* **Port:** `27019`
* **Username:** `sasadla`
* **Password:** `sasadla123*`
* **Authentication Database:** `admin` (or `DEFAULT`)

---

## 👤 Author

**Saarim Sadla**
Solutions Architect | Cloud & Platform Engineer | Data Engineer
