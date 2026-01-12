# 🧪 Quick Test Guide

## Opção 1: Swagger UI (Mais Fácil) ⭐

1. Abra no navegador: **http://localhost:8000/docs**
2. Você verá todos os endpoints disponíveis
3. Clique em qualquer endpoint para expandir
4. Clique em **"Try it out"**
5. Preencha os campos e clique em **"Execute"**

### Teste Rápido no Swagger:

**1. Health Check:**

- Endpoint: `GET /api/v1/health`
- Clique em "Try it out" → "Execute"

**2. Extração Síncrona:**

- Endpoint: `POST /api/v1/extract`
- Clique em "Try it out"
- No campo `text`, cole:

```
Date: 15/01/2024
Customer: John Smith
Amount: R$ 1.500,00
```

- Clique em "Execute"

**3. Upload de Arquivo (Assíncrono):**

- Endpoint: `POST /api/v1/upload`
- Clique em "Try it out"
- Clique em "Choose File" e selecione `sample_data.txt`
- Clique em "Execute"
- Copie o `job_id` retornado
- Use o endpoint `GET /api/v1/job/{job_id}` para verificar o status

---

## Opção 2: Script Python Automatizado

Execute o script de teste completo:

```bash
cd backend
python test_api.py
```

Este script testa:

- ✅ Health check
- ✅ Extração síncrona
- ✅ Upload de arquivo assíncrono
- ✅ Verificação de status do job

---

## Opção 3: cURL (Terminal)

### Health Check

```bash
curl http://localhost:8000/api/v1/health
```

### Extração Síncrona

```bash
curl -X POST "http://localhost:8000/api/v1/extract" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "text=Date: 15/01/2024 Customer: John Smith Amount: R$ 1.500,00"
```

### Upload de Arquivo

```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -F "file=@sample_data.txt"
```

Isso retorna um `job_id`. Use-o para verificar o status:

```bash
curl http://localhost:8000/api/v1/job/{job_id}
```

---

## Opção 4: Python Interativo

```python
import requests

# Health check
response = requests.get("http://localhost:8000/api/v1/health")
print(response.json())

# Extração síncrona
response = requests.post(
    "http://localhost:8000/api/v1/extract",
    data={"text": "Date: 15/01/2024 Customer: John Smith Amount: R$ 1.500,00"}
)
print(response.json())

# Upload de arquivo
with open("sample_data.txt", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/v1/upload",
        files={"file": f}
    )
    job_id = response.json()["job_id"]
    print(f"Job ID: {job_id}")

# Verificar status
response = requests.get(f"http://localhost:8000/api/v1/job/{job_id}")
print(response.json())
```

---

## 📊 O que Esperar nos Resultados

A API extrai:

- **Datas**: `15/01/2024`, `2024-01-25`, `10 Jan 2024`
- **Valores Monetários**: `R$ 1.500,00`, `$ 2,500.00`, `€ 3.000,00`, `£ 1,200.50`
- **Nomes**: `John Smith`, `Maria Silva`, `Dr. Robert Johnson`

Cada resposta inclui:

- Lista de dados extraídos
- Contagem total de matches
- Timestamp da extração
