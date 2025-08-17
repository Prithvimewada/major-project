from flask import Flask, render_template, request
from flask_cors import CORS, cross_origin
import pickle
import os
from features import featureExtraction

app = Flask(__name__)
CORS(app)

def load_model(model_type):
    """Load the specified machine learning model."""
    if model_type == 1:
        filename = 'DecisionTree.pickle'
    else:
        filename = 'RandomForest.pickle'
    
    # Check if model file exists
    if not os.path.exists(filename):
        raise FileNotFoundError(f"Model file '{filename}' not found.")
    
    # Load the model
    with open(filename, 'rb') as f:
        return pickle.load(f)

@app.route('/', methods=['GET'])
@cross_origin()
def homePage():
    """Render the home page."""
    return render_template("index.html")

@app.route('/predict', methods=['POST'])
@cross_origin()
def predict():
    """Process URL and return prediction."""
    try:
        # Get input from form
        url = request.form.get('url') or request.form.get('link')
        model_type = int(request.form.get('model', 1))  # Default to Decision Tree (1)
        
        if not url:
            return render_template('index.html', prediction_text="Please enter a URL")
        
        # Extract features from URL
        features = featureExtraction(url)
        
        # Load model and make prediction
        model = load_model(model_type)
        prediction = model.predict([features])[0]
        
        # Determine result message
        result = "Phishing" if prediction == 1 else "Legitimate"
        
        # Return result
        return render_template('result.html', pred=bool(prediction), link=url)
    
    except FileNotFoundError as e:
        return render_template('index.html', prediction_text=f"Error: {str(e)}")
    except Exception as e:
        print(f"Error during prediction: {str(e)}")
        return render_template('index.html', prediction_text=f"Error processing URL: {str(e)}")

if __name__ == "__main__":
    app.run(debug=True)
