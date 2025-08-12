import json
import boto3
import os

#setup
s3 = boto3.client('s3')

raw_bucket = os.environ.get('raw_bucket')
processed_bucket = os.environ.get('processed_bucket')

#lambda handler
def lambda_handler(event, context):
    source_key = event['detail']['object']['key']

    response = s3.get_object(Bucket=raw_bucket, Key=source_key)
    file_content = response['Body'].read().decode('utf-8')
    data = json.loads(file_content)

    #data transformation
    moves_list = []

    for i in data['movesVerbose']:
        moves_list.append(i['lan'])

    game_id = data['gameId']
    white_player = data['whitePlayer']['username']
    black_player = data['blackPlayer']['username']

    processed_data = {
        'game_info': {'game_id':game_id,
            'white': white_player,
            'black': black_player,
            'result': data['gameResult']},
        'moves':moves_list
    }

    #move processed data to s3
    destination_key = f'{game_id}_{white_player}_{black_player}.json'

    s3.put_object(
        Bucket=processed_bucket,
        Key=destination_key,
        Body=json.dumps(processed_data).encode('utf-8'),
        ContentType='application/json'
    )