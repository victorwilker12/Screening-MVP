# Triagem Inteligente


## Objetivos do projeto 

* MVP baseado em LLM para automatizar essa triagem e gerar ganhos imediatos de eficiência.


## 💻 Usando a aplicação
toda a aplicação está em docker 

Para deixar nossa aplicação On é necessário rodar o seguinte comando 

```
docker compose up --build 
```


## ☕ Como utilizar 

assim que todo o projeto subir via docker 3 aplicações estarão funcionando sendo elas :
1. MongoDB (usando a porta: http://0.0.0.0:27017)
2. API. (usando a porta: http://0.0.0.0:8000/docs)
3. Front (usando a porta: http://0.0.0.0:8501)

Acesse apenas a porta do Front para utilizar a aplicação:
 * http://0.0.0.0:8501
 * Baixe o csv para carregar na aplicação no link:
   * https://github.com/victorwilker12/Screening-MVP/blob/develop/tickets_atendimento_sinteticos_(2).csv