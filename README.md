# Django blog

A Django website with articles on tech, health and more, a personal blog,
and a contact form. Built with Django and PostgreSQL.

**Work in progress:** the project setup is done, and the pages come next.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r web/requirements.txt
cp .env.example .env    # set your own secrets and DEBUG=True
sudo docker compose --env-file .env -f infra/docker-compose.yml up -d
python3 web/manage.py migrate
python3 web/manage.py runserver
```
