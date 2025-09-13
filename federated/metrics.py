from sklearn.metrics import precision_score, recall_score, f1_score
import numpy as np

def calculate_precision(predictions, actuals):
    
    return precision_score(actuals, predictions, average="binary")

def calculate_recall(predictions, actuals):
    
    return recall_score(actuals, predictions, average="binary")

def calculate_f1_score(predictions, actuals):
    
    return f1_score(actuals, predictions, average="binary")

def calculate_rmse(predictions, actuals):

    return np.sqrt(np.mean((predictions - actuals) ** 2))

from sklearn.metrics import precision_score, recall_score, f1_score
import numpy as np

def evaluate_global_model(global_model, test_data):

    predictions = global_model.predict(test_data)
    actuals = test_data['rating'].values

    precision = precision_score(actuals, predictions.round(), average="binary")
    recall = recall_score(actuals, predictions.round(), average="binary")
    f1 = f1_score(actuals, predictions.round(), average="binary")
    rmse = np.sqrt(np.mean((predictions - actuals) ** 2))

    return {
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1,
        "RMSE": rmse
    }
