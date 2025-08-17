import pandas as pd
import numpy as np
import pickle
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from features import featureExtraction

def create_sample_dataset(dataset_path):
    """Create a sample dataset if one doesn't exist."""
    print(f"Warning: {dataset_path} not found. Creating a sample dataset for demonstration.")
    
    # Sample legitimate URLs
    legitimate_urls = [
        'https://www.google.com',
        'https://www.amazon.com',
        'https://www.facebook.com',
        'https://www.microsoft.com',
        'https://www.apple.com',
        'https://www.netflix.com',
        'https://www.youtube.com',
        'https://www.wikipedia.com',
        'http://www.liquidgeneration.com',
        'http://www.onlineanime.org',
        'http://www.rollingrproductions.com',
        'http://www.boutwellstudios.com',
        'http://www.blindruckus.com',
        'http://www.roadrecords.com',
        'http://www.coupestudios.com',
        'http://www.kellogg-rice.com',
        'http://www.sarley.com',
        'http://www.deadlyproductions.com',
        'http://www.rickaudio.com',
        'http://www.fmsystems.net',
        'http://www.gamebeatinc.com',
        'http://members.tripod.com',
        'http://www.loftinpro.com',
        'http://www.noisefloor.com',
        'http://www.wavegroup.com',
        'http://www.audiolinks.com',
        'http://business.fortunecity.com',
        'http://www.harkproductions.com',
        'http://www.loree-nelson.com',
        'http://www.thilldesign.com',
        'http://www.cgdesign.com',
        'http://www.moonaluna.net',
        'http://www.rjbstudio.com',
        'http://www.folioinc.com',
        'http://www.colorpagesinc.com',
        'http://www.svengoody.com',
        'http://www.doclivingston.com',
        'http://www.broadsideinteractive.com',
        'http://www.celticharper.com',
        'http://www.copelandesign.com',
        'http://www.gilmourcreative.com',
        'http://www.twentyfirst.co.uk'
    ]
    
    # Sample phishing URLs
    phishing_urls = [
        'http://googlle.com/login',
        'https://amaz0n-secure.com/signin',
        'http://faceb00k-login.net/verify',
        'http://micr0s0ft-update.com/security',
        'http://apple-id-verify.com/account',
        
        
    ]
    
    # Create DataFrame
    urls = legitimate_urls + phishing_urls
    labels = [0] * len(legitimate_urls) + [1] * len(phishing_urls)  # 0 for legitimate, 1 for phishing
    
    df = pd.DataFrame({
        'url': urls,
        'label': labels
    })
    
    # Save to CSV
    df.to_csv(dataset_path, index=False)
    print(f"Sample dataset saved to {dataset_path}")
    return df

def extract_features(df):
    """Extract features from URLs in the dataset."""
    print("Extracting features from URLs...")
    X = []
    for url in df['url'].values:
        try:
            features = featureExtraction(url)
            X.append(features)
        except Exception as e:
            print(f"Error extracting features from {url}: {e}")
            # Use a default feature vector of zeros as fallback
            X.append([0] * 16)  # Assuming 16 features based on feature extraction function
    
    X = np.array(X)
    y = df['label'].values
    
    print(f"Feature extraction complete. X shape: {X.shape}, y shape: {y.shape}")
    return X, y

def train_and_save_models(X_train, X_test, y_train, y_test):
    """Train and save the machine learning models."""
    # Train Decision Tree model
    print("Training Decision Tree model...")
    dt_model = DecisionTreeClassifier(random_state=42)
    dt_model.fit(X_train, y_train)
    
    # Save the Decision Tree model
    with open('DecisionTree.pickle', 'wb') as f:
        pickle.dump(dt_model, f)
    print("Decision Tree model saved to DecisionTree.pickle")
    
    # Train Random Forest model
    print("Training Random Forest model...")
    rf_model = RandomForestClassifier(random_state=42, n_estimators=100)
    rf_model.fit(X_train, y_train)
    
    # Save the Random Forest model
    with open('RandomForest.pickle', 'wb') as f:
        pickle.dump(rf_model, f)
    print("Random Forest model saved to RandomForest.pickle")
    
    # Evaluate models
    dt_score = dt_model.score(X_test, y_test)
    rf_score = rf_model.score(X_test, y_test)
    
    print(f"Decision Tree Accuracy: {dt_score:.4f}")
    print(f"Random Forest Accuracy: {rf_score:.4f}")
    
    return dt_model, rf_model

def main():
    """Main function to orchestrate the model training process."""
    # Check if dataset exists
    dataset_path = 'dataset.csv'
    if not os.path.exists(dataset_path):
        df = create_sample_dataset(dataset_path)
    else:
        # Load existing dataset
        df = pd.read_csv(dataset_path)
    
    print(f"Dataset loaded with {len(df)} entries")
    
    # Extract features
    X, y = extract_features(df)
    
    # Split the dataset
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train and save models
    train_and_save_models(X_train, X_test, y_train, y_test)

if __name__ == "__main__":
    main()
