#FROM python:3.11-slim
#
#WORKDIR /app
#COPY requirements.txt .
#RUN pip install --no-cache-dir -r requirements.txt
#
## цел проект за да ја најде базата ../kod_Kripto_final.db
#COPY .. /project
#WORKDIR /project/data_service
#
#EXPOSE 5001
#CMD ["python", "app.py"]

FROM python:3.11-slim

# Работен директориум за data_service
WORKDIR /app

# Инсталирај зависности
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирај го целиот data_service код во /app
COPY . .
COPY ../kod_Kripto_final.db /app/kod_Kripto_final.db

EXPOSE 5001

CMD ["python", "app.py"]
