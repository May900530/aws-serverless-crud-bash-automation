import json
import boto3
import os
from decimal import Decimal

# Initialize DynamoDB client
dynamodb = boto3.resource('dynamodb')
table_name = os.environ.get('TABLE_NAME', 'demo-table')
table = dynamodb.Table(table_name)

def lambda_handler(event, context):
    """
    Lambda handler for CRUD operations on DynamoDB
    """
    print(f"Received event: {json.dumps(event)}")
    
    http_method = event.get('httpMethod', '')
    path = event.get('path', '')
    
    try:
        # Root path - health check
        if path == '/' or path == '':
            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'message': 'Hello from Lambda!',
                    'table': table_name
                })
            }
        
        # GET /items/{id}
        if http_method == 'GET' and path.startswith('/items/'):
            item_id = path.split('/')[-1]
            response = table.get_item(Key={'id': item_id})
            
            if 'Item' not in response:
                return {
                    'statusCode': 404,
                    'headers': {'Content-Type': 'application/json'},
                    'body': json.dumps({'error': 'Item not found'})
                }
            
            return {
                'statusCode': 200,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps(response['Item'], default=decimal_default)
            }
        
        # POST /items
        if http_method == 'POST' and path == '/items':
            body = json.loads(event.get('body', '{}'))
            
            if 'id' not in body:
                return {
                    'statusCode': 400,
                    'headers': {'Content-Type': 'application/json'},
                    'body': json.dumps({'error': 'Missing required field: id'})
                }
            
            table.put_item(Item=body)
            
            return {
                'statusCode': 201,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({'message': 'Item created', 'item': body})
            }
        
        # PUT /items/{id}
        if http_method == 'PUT' and path.startswith('/items/'):
            item_id = path.split('/')[-1]
            body = json.loads(event.get('body', '{}'))
            
            update_expression = "SET "
            expression_values = {}
            expression_names = {}
            
            for key, value in body.items():
                if key != 'id':
                    update_expression += f"#{key} = :{key}, "
                    expression_values[f":{key}"] = value
                    expression_names[f"#{key}"] = key
            
            update_expression = update_expression.rstrip(', ')
            
            response = table.update_item(
                Key={'id': item_id},
                UpdateExpression=update_expression,
                ExpressionAttributeValues=expression_values,
                ExpressionAttributeNames=expression_names,
                ReturnValues='ALL_NEW'
            )
            
            return {
                'statusCode': 200,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps(response['Attributes'], default=decimal_default)
            }
        
        # DELETE /items/{id}
        if http_method == 'DELETE' and path.startswith('/items/'):
            item_id = path.split('/')[-1]
            table.delete_item(Key={'id': item_id})
            
            return {
                'statusCode': 200,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({'message': 'Item deleted'})
            }
        
        # Method not allowed
        return {
            'statusCode': 405,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'error': 'Method not allowed'})
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'error': str(e)})
        }

def decimal_default(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError
