# ResearchIQ

Full-stack AI Research Paper Assistant (React + Vite frontend on GitHub Pages, Django + DRF + PostgreSQL + Redis + DSPy + Gemini backend on GCP Always Free `e2-micro`).

## Zero-Cost Architecture

- **Frontend:** React (Vite) static site deployed to **GitHub Pages** (`https://nandini40.github.io/ResearchIQ/`).
- **Backend:** Django + Gunicorn + PostgreSQL + Redis (`appendonly yes`) running in Docker Compose on a single GCP Always Free `e2-micro` VM (1 GB RAM).
- **AI Engine:** PyPDF text extraction, Sentence Transformers (`all-MiniLM-L6-v2`) + FAISS semantic search, DSPy `ChainOfThought` + Google Gemini (`gemini-3.8-flash`).
- **Security:** Time-based Admin login (`HHMM`, `hmac.compare_digest`), short-lived JWTs (`HS256`), Redis exponential brute-force lockout, DRF serializer input whitelisting, strict CORS/CSP headers, and atomic credit deduction (`redis.lock` + `select_for_update()`).

## Deploy Backend (GCP Always Free `e2-micro`)

```bash
gcloud compute instances create researchiq-vm \
  --zone=us-central1-a \
  --machine-type=e2-micro \
  --image-family=ubuntu-2404-lts-amd64 \
  --image-project=ubuntu-os-cloud \
  --boot-disk-size=30GB \
  --tags=http-server,https-server

gcloud compute firewall-rules create allow-researchiq-8000 \
  --allow=tcp:8000 --target-tags=http-server

gcloud compute ssh researchiq-vm --zone=us-central1-a
sudo fallocate -l 1G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER && newgrp docker

git clone https://github.com/nandini40/ResearchIQ.git
cd ResearchIQ
cp backend/.env.example backend/.env
# Set SECRET_KEY, JWT_SECRET_KEY, GEMINI_API_KEY, DB_PASSWORD, ALLOWED_HOSTS in backend/.env
docker compose up -d --build
docker compose exec backend python manage.py makemigrations accounts credits papers
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py createsuperuser
```

## Deploy Frontend (GitHub Pages)

```bash
cd frontend
cp .env.example .env
# Set VITE_API_URL=http://<YOUR_GCP_VM_IP>:8000 (or your HTTPS domain) in .env
npm install
npm run deploy
```
