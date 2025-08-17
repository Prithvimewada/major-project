import requests

url = 'http://127.0.0.1:5000/predict'  # Make sure the URL is correct
headers = {'Content-Type': 'application/json'}
data = {'url': 'http://www.example.com'}

response = requests.post(url, json=data, headers=headers)

# Output the prediction
print(response.json())
