# AWS Serverless CRUD API - Demo

![AWS](https://img.shields.io/badge/AWS-Cloud-orange?logo=amazon-aws)
![Lambda](https://img.shields.io/badge/Lambda-Serverless-blue?logo=aws-lambda)
![DynamoDB](https://img.shields.io/badge/DynamoDB-NoSQL-blue?logo=amazon-dynamodb)
![API Gateway](https://img.shields.io/badge/API_Gateway-REST-green?logo=amazon-api-gateway)

## Objetivos del Proyecto

- Implementar una API serverless completa usando AWS Lambda, DynamoDB y API Gateway
- Demostrar habilidades en desarrollo serverless y servicios gestionados de AWS
- Automatizar el despliegue y limpieza de recursos usando bash scripts y AWS CLI
- Configurar monitoreo proactivo con CloudWatch (dashboard y alarmas)
- Implementar buenas prácticas de seguridad con IAM roles y políticas de mínimo privilegio
- Gestionar costos efectivamente con AWS Budgets y Free Tier

## Descripción

Este proyecto implementa una API REST serverless en AWS que permite realizar operaciones CRUD (Create, Read, Update, Delete) sobre una base de datos NoSQL. La arquitectura utiliza servicios completamente gestionados para maximizar la escalabilidad y minimizar los costos operativos.

La aplicación está construida con los siguientes servicios de AWS:
- **AWS Lambda**: Función serverless que procesa las peticiones HTTP
- **Amazon DynamoDB**: Base de datos NoSQL para almacenar los items
- **API Gateway**: Punto de entrada público para las peticiones REST
- **CloudWatch**: Monitoreo de métricas, logs y alarmas
- **IAM**: Gestión de permisos y roles de ejecución
- **AWS Budgets**: Control de costos con alertas automáticas

## Arquitectura

```
┌─────────────┐      ┌──────────────────┐      ┌─────────────────┐
│   Cliente   │─────▶│   API Gateway    │─────▶│  Lambda Function│
│  (HTTP/S)   │      │   (REST API)     │      │  (Python 3.11)  │
└─────────────┘      └──────────────────┘      └────────┬────────┘
                                                          │
                     ┌────────────────────────────────────┼─────────┐
                     │                                    ▼         │
                     │                            ┌──────────────┐  │
                     │                            │   DynamoDB   │  │
                     │                            │  (demo-table)│  │
                     │                            └──────────────┘  │
                     ▼                                               ▼
              ┌─────────────┐                              ┌──────────────┐
              │ CloudWatch  │                              │ AWS Budgets  │
              │ (Logs/Alarms)│                             │ ($25/month)  │
              └─────────────┘                              └──────────────┘
```

## Tecnologías Utilizadas

| Categoría          | Tecnología               | Versión/Detalles                |
|--------------------|--------------------------|----------------------------------|
| Cloud Provider     | AWS                      | Región: eu-north-1 (Stockholm)  |
| Compute            | AWS Lambda               | Runtime: Python 3.11            |
| Storage            | Amazon DynamoDB          | Modo: PAY_PER_REQUEST           |
| API Management     | API Gateway              | REST API v1                     |
| Observability      | CloudWatch               | Logs + Dashboard + Alarms       |
| Security           | IAM                      | Roles + Policies                |
| Cost Management    | AWS Budgets              | Límite: $25 USD/mes             |
| Scripting          | Bash                     | Para automatización             |
| CLI                | AWS CLI                  | v2                              |
| Language           | Python                   | 3.11                            |
| IaC                | AWS CLI (scripts)        | Bash automation                 |

## Estructura del Proyecto

```
AWS/
├── function-src/
│   ├── lambda_function.py    # Handler de Lambda con lógica CRUD
│   └── requirements.txt      # Dependencias (boto3)
├── scripts/
│   ├── cleanup-all.sh        # Script de limpieza completa
│   └── setup-monitoring.sh   # Configuración de CloudWatch
├── .gitignore               # Archivos excluidos de Git
└── README.md                # Este archivo
```

## Prerrequisitos

1. **Cuenta de AWS**: Cuenta activa con acceso a Free Tier
2. **AWS CLI v2**: Instalado y configurado con credenciales válidas
3. **Permisos IAM**: Usuario con permisos para Lambda, DynamoDB, API Gateway, CloudWatch, IAM, Budgets
4. **Bash Shell**: Para ejecutar scripts de automatización (Git Bash en Windows o terminal nativa en Linux/Mac)

## Configuración

### Opción 1: AWS CloudShell (Recomendado)
- Accede a AWS Console y abre CloudShell
- Ya incluye AWS CLI configurado y bash
- Sin necesidad de configurar credenciales

### Opción 2: Entorno Local
```bash
# Verificar instalación de AWS CLI
aws --version

# Configurar credenciales (si aún no está hecho)
aws configure
# AWS Access Key ID: tu_access_key
# AWS Secret Access Key: tu_secret_key
# Default region: eu-north-1
# Default output format: json
```

## Despliegue

### Opción 1: Despliegue Automático
```bash
# Clonar el repositorio
git clone https://github.com/May900530/aws-serverless-crud-demo.git
cd aws-serverless-crud-demo

# Ejecutar script de despliegue (crear este script si necesitas automatización completa)
# Por ahora, seguir pasos manuales detallados abajo
```

### Opción 2: Despliegue Manual Paso a Paso

#### 1. Crear la tabla de DynamoDB
```bash
aws dynamodb create-table \
    --table-name demo-table \
    --attribute-definitions AttributeName=id,AttributeType=S \
    --key-schema AttributeName=id,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST \
    --region eu-north-1
```

#### 2. Crear el rol IAM para Lambda
```bash
# Crear el rol
aws iam create-role \
    --role-name demo-lambda-exec-role \
    --assume-role-policy-document '{
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": {"Service": "lambda.amazonaws.com"},
            "Action": "sts:AssumeRole"
        }]
    }'

# Adjuntar políticas necesarias
aws iam attach-role-policy \
    --role-name demo-lambda-exec-role \
    --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole

aws iam attach-role-policy \
    --role-name demo-lambda-exec-role \
    --policy-arn arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess
```

#### 3. Desplegar la función Lambda
```bash
# Crear el paquete de deployment
cd function-src
zip -r ../function.zip lambda_function.py

# Crear la función Lambda
aws lambda create-function \
    --function-name demo-crud-lambda \
    --runtime python3.11 \
    --role arn:aws:iam::$(aws sts get-caller-identity --query Account --output text):iam::role/demo-lambda-exec-role \
    --handler lambda_function.lambda_handler \
    --zip-file fileb://../function.zip \
    --timeout 30 \
    --memory-size 128 \
    --region eu-north-1
```

#### 4. Crear API Gateway y configurar integración
```bash
# Crear REST API
API_ID=$(aws apigateway create-rest-api \
    --name demo-rest-api \
    --region eu-north-1 \
    --query 'id' --output text)

# Obtener el root resource ID
ROOT_ID=$(aws apigateway get-resources \
    --rest-api-id $API_ID \
    --region eu-north-1 \
    --query 'items[0].id' --output text)

# Crear método ANY en root
aws apigateway put-method \
    --rest-api-id $API_ID \
    --resource-id $ROOT_ID \
    --http-method ANY \
    --authorization-type NONE \
    --region eu-north-1

# Configurar integración con Lambda
LAMBDA_ARN="arn:aws:lambda:eu-north-1:$(aws sts get-caller-identity --query Account --output text):function:demo-crud-lambda"

aws apigateway put-integration \
    --rest-api-id $API_ID \
    --resource-id $ROOT_ID \
    --http-method ANY \
    --type AWS_PROXY \
    --integration-http-method POST \
    --uri "arn:aws:apigateway:eu-north-1:lambda:path/2015-03-31/functions/$LAMBDA_ARN/invocations" \
    --region eu-north-1

# Crear recurso proxy para rutas dinámicas
PROXY_ID=$(aws apigateway create-resource \
    --rest-api-id $API_ID \
    --parent-id $ROOT_ID \
    --path-part '{proxy+}' \
    --region eu-north-1 \
    --query 'id' --output text)

aws apigateway put-method \
    --rest-api-id $API_ID \
    --resource-id $PROXY_ID \
    --http-method ANY \
    --authorization-type NONE \
    --region eu-north-1

aws apigateway put-integration \
    --rest-api-id $API_ID \
    --resource-id $PROXY_ID \
    --http-method ANY \
    --type AWS_PROXY \
    --integration-http-method POST \
    --uri "arn:aws:apigateway:eu-north-1:lambda:path/2015-03-31/functions/$LAMBDA_ARN/invocations" \
    --region eu-north-1

# Desplegar a stage prod
aws apigateway create-deployment \
    --rest-api-id $API_ID \
    --stage-name prod \
    --region eu-north-1

# Otorgar permisos a API Gateway para invocar Lambda
aws lambda add-permission \
    --function-name demo-crud-lambda \
    --statement-id apigateway-invoke \
    --action lambda:InvokeFunction \
    --principal apigateway.amazonaws.com \
    --source-arn "arn:aws:execute-api:eu-north-1:$(aws sts get-caller-identity --query Account --output text):$API_ID/*/*" \
    --region eu-north-1
```

#### 5. Configurar monitoreo con CloudWatch (Opcional)
```bash
cd scripts
chmod +x setup-monitoring.sh
./setup-monitoring.sh
```

## Verificación

### Obtener la URL del API
```bash
echo "https://$API_ID.execute-api.eu-north-1.amazonaws.com/prod"
```

### Probar los endpoints

```bash
# Health check
curl https://tu-api-id.execute-api.eu-north-1.amazonaws.com/prod/

# Crear un item
curl -X POST https://tu-api-id.execute-api.eu-north-1.amazonaws.com/prod/items \
  -H "Content-Type: application/json" \
  -d '{"id": "1", "name": "Laptop", "price": 1299.99}'

# Listar todos los items
curl https://tu-api-id.execute-api.eu-north-1.amazonaws.com/prod/items

# Obtener un item específico
curl https://tu-api-id.execute-api.eu-north-1.amazonaws.com/prod/items/1

# Actualizar un item
curl -X PUT https://tu-api-id.execute-api.eu-north-1.amazonaws.com/prod/items/1 \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop Pro", "price": 1499.99}'

# Eliminar un item
curl -X DELETE https://tu-api-id.execute-api.eu-north-1.amazonaws.com/prod/items/1
```

### Verificar logs en CloudWatch
```bash
aws logs tail /aws/lambda/demo-crud-lambda --follow
```

## Destruir Infraestructura

### Opción 1: Script Automático
```bash
cd scripts
chmod +x cleanup-all.sh
./cleanup-all.sh
```

### Opción 2: Limpieza Manual
```bash
# 1. Eliminar dashboard de CloudWatch
aws cloudwatch delete-dashboards --dashboard-names demo-lambda-dashboard --region eu-north-1

# 2. Eliminar alarmas de CloudWatch
aws cloudwatch delete-alarms \
    --alarm-names demo-lambda-errors demo-lambda-duration demo-lambda-throttles \
    --region eu-north-1

# 3. Eliminar API Gateway
API_ID=$(aws apigateway get-rest-apis --region eu-north-1 --query "items[?name=='demo-rest-api'].id" --output text)
aws apigateway delete-rest-api --rest-api-id $API_ID --region eu-north-1

# 4. Eliminar función Lambda
aws lambda delete-function --function-name demo-crud-lambda --region eu-north-1

# 5. Eliminar logs de CloudWatch
aws logs delete-log-group --log-group-name /aws/lambda/demo-crud-lambda --region eu-north-1

# 6. Eliminar tabla de DynamoDB
aws dynamodb delete-table --table-name demo-table --region eu-north-1

# 7. Eliminar rol IAM
aws iam detach-role-policy \
    --role-name demo-lambda-exec-role \
    --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole

aws iam detach-role-policy \
    --role-name demo-lambda-exec-role \
    --policy-arn arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess

aws iam delete-role --role-name demo-lambda-exec-role
```

## Costos Estimados

| Servicio       | Uso Mensual Estimado | Costo (Free Tier)  | Costo (Post Free Tier) |
|----------------|----------------------|--------------------|------------------------|
| Lambda         | 10,000 invocaciones  | $0.00             | $0.0000002/invocación  |
| DynamoDB       | 1M lecturas, 1M escrituras | $0.00    | $0.25/M lecturas       |
| API Gateway    | 100,000 llamadas     | $0.00             | $3.50/M llamadas       |
| CloudWatch     | 5 métricas, 3 alarmas| $0.00             | $0.10/alarma           |
| **TOTAL**      |                      | **$0.00**         | **~$5-10/mes**         |

**AWS Budget configurado**: $25 USD/mes con alertas al 85%, 100% y forecasted 100%

## Seguridad

### Implementado
- Rol IAM con principio de mínimo privilegio para Lambda
- Políticas gestionadas de AWS para permisos controlados
- Autenticación de API Gateway mediante IAM (configurable)
- CloudWatch Logs para auditoría

### Buenas Prácticas
- No hardcodear credenciales en el código
- Usar variables de entorno para configuración sensible
- Implementar rate limiting en API Gateway
- Habilitar CloudTrail para auditoría completa

### Mejoras Opcionales
- Implementar autenticación con AWS Cognito o API Keys
- Habilitar CORS solo para dominios específicos
- Usar AWS WAF para protección contra ataques
- Implementar encriptación en DynamoDB

## Errores y Soluciones

### Error 1: "Unable to find module 'aws-sdk'"
**Causa**: Node.js 18 no incluye aws-sdk preinstalado
**Solución**: Cambiar runtime a Node.js 16 o incluir aws-sdk en el paquete de deployment

### Error 2: API Gateway retorna "Bad Request"
**Causa**: Incompatibilidad entre HTTP API (v2) y REST API (v1)
**Solución**: Usar REST API con integración AWS_PROXY

### Error 3: Lambda no tiene permisos para DynamoDB
**Causa**: Falta política IAM en el rol de ejecución
**Solución**: Adjuntar `AmazonDynamoDBFullAccess` al rol de Lambda

### Error 4: CloudWatch Dashboard no se crea
**Causa**: JSON mal formado en el dashboard body
**Solución**: Validar JSON con `jq` o simplificar widgets

## Aprendizajes Clave

### 1. Arquitectura Serverless
- Ventajas: escalabilidad automática, pago por uso, sin gestión de servidores
- Desafíos: cold starts, límites de timeout, depuración compleja
- Trade-offs: costo vs control, latencia vs escalabilidad

### 2. AWS Lambda
- Configuración óptima: 128MB memoria para operaciones simples
- Timeout: 30 segundos suficiente para operaciones CRUD
- Packaging: boto3 preinstalado en runtime Python, minimizar dependencias
- Logs estructurados facilitan debugging con CloudWatch Logs Insights

### 3. Amazon DynamoDB
- PAY_PER_REQUEST ideal para workloads impredecibles
- Diseño de clave primaria crítico para rendimiento
- Conversión de Decimal a float necesaria para JSON serialization
- Operaciones atómicas con condiciones para consistencia

### 4. API Gateway
- REST API (v1) vs HTTP API (v2): compatibilidad y características
- AWS_PROXY simplifica integración con Lambda
- Despliegue en stages (dev, staging, prod) para CI/CD
- Rate limiting y throttling esenciales para producción

### 5. CloudWatch Observability
- Logs centralizados con /aws/lambda/{function-name}
- Dashboards personalizados para visualización de métricas
- Alarmas proactivas para detectar errores antes de afectar usuarios
- Insights para queries complejas en logs JSON

### 6. IAM Security
- Principio de mínimo privilegio: solo permisos necesarios
- Roles > Users para servicios de AWS
- Políticas gestionadas vs inline: mantenibilidad vs especificidad
- AssumeRole policy permite que Lambda asuma el rol

### 7. AWS CLI y Bash Scripting
- Automatización reduce errores humanos y acelera deployments
- Scripts idempotentes permiten re-ejecución segura
- Query syntax de AWS CLI (`--query`) potente para parsing JSON
- Error handling con exit codes y validaciones

### 8. Cost Optimization
- Free Tier requiere monitoreo activo con Budgets
- Recursos olvidados generan costos innecesarios: scripts de cleanup críticos
- CloudWatch puede ser costoso con muchas métricas: filtrar por necesidad
- DynamoDB PAY_PER_REQUEST más económico para tráfico bajo/variable

### 9. DevOps Best Practices
- Infrastructure as Code permite versionado y reproducibilidad
- Health checks esenciales para monitoreo de disponibilidad
- Documentation actualizada reduce fricción en onboarding
- Cleanup automático previene deuda técnica y costos ocultos

## Contribuciones

Las contribuciones son bienvenidas. Para contribuir:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## Autor

**Maisbeiby Ramon**
- LinkedIn: [linkedin.com/in/maisbeiby-ramon](https://www.linkedin.com/in/maisbeiby-ramon-rosales-3ba49024b/)
- GitHub: [@May900530](https://github.com/May900530)
- Email: maisbeibyramonrosales@gmail.com

## Agradecimientos

- AWS Documentation por los excelentes tutoriales y guías
- AWS Free Tier por permitir experimentación sin costo
- AWS CLI Reference por la documentación completa de comandos
- Comunidad DevOps por compartir best practices
- AWS Well-Architected Framework por los principios de diseño

---

**Quick Start**:
```bash
# Clonar y navegar
git clone https://github.com/May900530/aws-serverless-crud-demo.git
cd aws-serverless-crud-demo

# Seguir pasos de despliegue manual arriba
# o ejecutar scripts de automatización
```
