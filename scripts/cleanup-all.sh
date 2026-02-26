#!/bin/bash

REGION="eu-north-1"

echo "=========================================="
echo "CLEANUP AWS RESOURCES"
echo "=========================================="
echo ""

# Delete CloudWatch Dashboard
echo "[1/7] Deleting CloudWatch Dashboard..."
aws cloudwatch delete-dashboards \
  --dashboard-names demo-lambda-dashboard \
  --region $REGION 2>/dev/null
echo "Done"

# Delete CloudWatch Alarms
echo ""
echo "[2/7] Deleting CloudWatch Alarms..."
aws cloudwatch delete-alarms \
  --alarm-names demo-crud-lambda-errors demo-crud-lambda-duration demo-crud-lambda-throttles \
  --region $REGION 2>/dev/null
echo "Done"

# Get API Gateway ID
echo ""
echo "[3/7] Deleting API Gateway..."
API_ID=$(aws apigateway get-rest-apis --region $REGION --query "items[?name=='demo-rest-api'].id" --output text)
if [ ! -z "$API_ID" ]; then
    aws apigateway delete-rest-api --rest-api-id $API_ID --region $REGION
    echo "API Gateway deleted: $API_ID"
else
    echo "No API Gateway found"
fi

# Delete Lambda Function
echo ""
echo "[4/7] Deleting Lambda Function..."
aws lambda delete-function \
  --function-name demo-crud-lambda \
  --region $REGION 2>/dev/null
echo "Done"

# Delete Lambda Log Group
echo ""
echo "[5/7] Deleting Lambda Log Group..."
aws logs delete-log-group \
  --log-group-name /aws/lambda/demo-crud-lambda \
  --region $REGION 2>/dev/null
echo "Done"

# Delete DynamoDB Table
echo ""
echo "[6/7] Deleting DynamoDB Table..."
aws dynamodb delete-table \
  --table-name demo-table \
  --region $REGION 2>/dev/null
echo "Done"

# Delete IAM Role
echo ""
echo "[7/7] Deleting IAM Role..."
ROLE_NAME="demo-lambda-exec-role"
POLICIES=$(aws iam list-attached-role-policies --role-name $ROLE_NAME --query 'AttachedPolicies[*].PolicyArn' --output text 2>/dev/null)
for POLICY in $POLICIES; do
    aws iam detach-role-policy --role-name $ROLE_NAME --policy-arn $POLICY 2>/dev/null
done
aws iam delete-role --role-name $ROLE_NAME 2>/dev/null
echo "Done"

echo ""
echo "=========================================="
echo "CLEANUP COMPLETED"
echo "=========================================="
