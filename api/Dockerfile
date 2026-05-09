FROM python:3.13-slim

WORKDIR /app

COPY ./requirements.txt /app
RUN pip install -r requirements.txt --no-cache-dir

COPY ./app.py /app

EXPOSE 5000

CMD [ "gunicorn", "-w", "2", "-b", "0.0.0.0:5000", "app:app" ]