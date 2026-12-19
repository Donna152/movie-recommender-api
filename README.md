# 🎬 Movie Recommender: FastAPI + Docker + AWS

A content-based movie recommender built on the **TMDB 5000** dataset, served as a **FastAPI** web app, packaged with **Docker** and deployed on **AWS EC2**.
Pick a movie and get 12 similar movies, re-ranked so that the more popular and better-rated ones come first, with posters from the TMDB API.

**🔗 Live demo:** `http://<your-ec2-public-ip>` *(add your link after deployment)*

---

## 📌 How It Works

1. **Feature engineering** (notebook): each movie gets a weighted `tags` text built from genres (×5), keywords, top 3 cast, director and lead studio (×3), and the first two sentences of the overview (×2).
2. **Vectorization**: tags are stemmed and turned into **TF-IDF** vectors (5,000 features).
3. **Similarity**: **cosine similarity** between all movies; only the **top 20 neighbours** per movie are saved (under 1 MB instead of ~185 MB).
4. **Hybrid re-ranking** (API): `score = 0.7 × similarity + 0.3 × quality`, where `quality = 0.6 × popularity + 0.4 × rating` (min-max normalized among the 20 candidates).
5. **Serving**: FastAPI loads the artifacts once at start-up and fetches the 12 posters from TMDB **in parallel**.

## 🛠️ Tech Stack
Python · pandas · scikit-learn · NLTK · **FastAPI** · Pydantic · httpx · HTML · CSS · JavaScript · **Docker** · **AWS EC2** · pytest

## 📁 Project Structure

```
movie-recommender-api/
├── app/
│   ├── main.py            # FastAPI routes: web page, /api/recommend, /api/movies/search, /health
│   ├── recommender.py     # loads the artifacts and does the hybrid re-ranking
│   ├── tmdb.py            # parallel poster fetching with timeout and caching
│   ├── schemas.py         # Pydantic response models
│   ├── config.py          # settings from environment variables
│   ├── templates/
│   │   └── index.html     # the web page (HTML)
│   └── static/
│       ├── style.css      # black theme styles
│       └── script.js      # search, autocomplete and results
├── artifacts/
│   ├── movies.pkl         # created by the notebook (section 10)
│   └── neighbors.pkl      # created by the notebook (section 10)
├── datasets/
│   └── archive.zip        # the TMDB 5000 dataset (movies + credits CSVs), archived
├── tests/                 # pytest tests (run without the real dataset)
├── Images/
│   ├── diagrams/
│   └── results/
├── Movie_Recommender_System.ipynb   # data processing, model building and evaluation
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
├── .env.example
└── README.md
```

## 🔌 API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| GET | `/` | Web page |
| GET | `/api/recommend?title=Avatar&n=12` | Top-n recommendations (n from 1 to 20) |
| GET | `/api/movies/search?q=ava` | Title search for the autocomplete |
| GET | `/health` | Health check |
| GET | `/docs` | Interactive API documentation (Swagger) |

Example response:
```json
{
  "query": {"movie_id": 19995, "title": "Avatar", "poster_url": "https://image.tmdb.org/t/p/w500/..."},
  "recommendations": [
    {"movie_id": 679, "title": "Aliens", "similarity": 0.27, "vote_average": 7.7, "popularity": 67.6, "score": 0.42, "poster_url": "..."}
  ]
}
```

---

## 🚀 Getting Started

### 1. Create the artifacts
> The `artifacts/` folder already contains `movies.pkl` and `neighbors.pkl`, so you can **skip this step** if you only want to run the app.

The dataset is included in the `datasets/` folder as `archive.zip` (source: [TMDB 5000 dataset on Kaggle](https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata)).
1. Extract `archive.zip` and put `tmdb_5000_movies.csv` and `tmdb_5000_credits.csv` next to the notebook.
2. Run all cells. Section **10. Export for Deployment** creates `movies.pkl` and `neighbors.pkl`.
3. Move both files into the `artifacts/` folder.

> Use the **same pandas and numpy versions** in the notebook and in `requirements.txt`. A pickle made with one pandas version may not load with another.

### 2. Add your TMDB key
Create a free API key at [themoviedb.org](https://www.themoviedb.org/settings/api), then:
```bash
cp .env.example .env      # then put your key in .env
```

### 3a. Run locally with Python
```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate      # Linux / Mac
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://localhost:8000

### 3b. Run locally with Docker
```bash
docker compose up --build
```
Open http://localhost

### Run the tests
```bash
pip install -r requirements-dev.txt
pytest
```

---

## ☁️ Deploy on AWS EC2

> **Before anything:** in the AWS console, go to **Billing → Budgets** and create a budget alert (for example $1), so you never get a surprise bill.

**1. Launch an instance**
- EC2 → **Launch instance** → name it `movie-recommender`.
- AMI: **Ubuntu Server 24.04 LTS**. Instance type: **t3.micro** (or **t2.micro**, whichever is free-tier eligible in your region).
- Key pair: create one and download the `.pem` file.
- **Security group** inbound rules:
  - **SSH (22)** from **My IP** only
  - **HTTP (80)** from **Anywhere**

**2. Connect**
```bash
chmod 400 movie-key.pem           # on Windows, use PowerShell or Git Bash
ssh -i movie-key.pem ubuntu@<public-ip>
```

**3. Install Docker**
```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2 git
sudo usermod -aG docker ubuntu
exit                              # log out and SSH in again so the group change applies
```

**4. Get the code and add the key**
```bash
git clone https://github.com/Donna152/<repo-name>.git
cd <repo-name>
cp .env.example .env
nano .env                         # paste your TMDB key, save with Ctrl+O, exit with Ctrl+X
```

**5. Run**
```bash
docker compose up -d --build
docker ps                         # status should become "healthy"
```
Open `http://<public-ip>` in your browser. 🎉

**Update after a new push**
```bash
git pull && docker compose up -d --build
```

**Stop the server when you don't need it** (EC2 → Instances → Stop) to save free-tier hours. The public IP changes after a restart, unless you attach an **Elastic IP**.

---

## 🔐 Security
- The TMDB key lives only in `.env` (ignored by Git and Docker), never in the code.
- The container runs as a **non-root** user and has a **health check**.
- Inputs are validated (title length, `n` between 1 and 20); unknown titles return a clear **404**.
- SSH is open only to your own IP.

## ⚠️ Limitations
- Content-based only: no personalization or user history.
- Feature weights and the 70/30 blend were chosen by hand.
- The dataset covers about 4,800 mostly English movies, up to 2017.

## 📄 License & Credits
Educational and portfolio project. Movie data from the [TMDB 5000 Movie Dataset](https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata).
This product uses the TMDB API but is not endorsed or certified by TMDB.

## 👤 Author
**Donna Ahmed Mohamed** · [LinkedIn](https://www.linkedin.com/in/donna-ahmed-/) · [GitHub](https://github.com/Donna152)
