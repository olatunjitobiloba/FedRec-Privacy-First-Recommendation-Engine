import sys
import os
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from models.matrix_factorization import MatrixFactorizationModel

try:
    from utils.privacy_utils import ApplePrivacyStandards, create_privacy_engine
except ImportError:

    class ApplePrivacyStandards:
        def __init__(self, epsilon=1.0, k_anonymity=5):
            self.epsilon = epsilon
            self.k_anonymity = k_anonymity
            self.privacy_budget_used = 0.0
    
    def create_privacy_engine(epsilon=1.0, k_anonymity=5):
        return ApplePrivacyStandards(epsilon=epsilon, k_anonymity=k_anonymity)

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

def simulate_device_data(data, num_devices):
    """Original function - split single dataset across devices"""
    user_ids = data['user_id'].unique()
    np.random.shuffle(user_ids)
    user_splits = np.array_split(user_ids, num_devices)

    device_data = []
    for user_subset in user_splits:
        device_subset = data[data['user_id'].isin(user_subset)]
        device_data.append(device_subset)

    return device_data

def simulate_apple_ecosystem_devices(data_paths, num_devices):
    print(f"ðŸŽ Simulating Apple Ecosystem across {num_devices} devices...")
    privacy_engine = create_privacy_engine(epsilon=1.0, k_anonymity=5)
    print("🔒 Privacy Protection: ACTIVATED")
    all_datasets = []
    dataset_names = []
    
    for i, path in enumerate(data_paths):
        try:
            print(f"ðŸ“± Loading dataset {i+1}: {path}")
            data = pd.read_csv(path)
            
            from utils.privacy_utils import apply_apple_privacy_pipeline
            print(f"  🛡️ Applying privacy protection to dataset {i+1}...")
            data = apply_apple_privacy_pipeline(data, privacy_engine)
            print(f"  ✅ Privacy protection applied!")


            required_cols = ['user_id', 'item_id', 'rating']
            missing_cols = [col for col in required_cols if col not in data.columns]
            
            if missing_cols:
                print(f"âš ï¸  Warning: Missing columns {missing_cols} in {path}")
                continue
            

            data['source'] = f'dataset_{i+1}'
            all_datasets.append(data)
            dataset_names.append(path.split('/')[-1])
            
        except FileNotFoundError:
            print(f"âŒ File not found: {path}")
            continue
        except Exception as e:
            print(f"âŒ Error loading {path}: {e}")
            continue
    
    if not all_datasets:
        raise ValueError("No valid datasets loaded!")
    

    all_users = set()
    for dataset in all_datasets:
        all_users.update(dataset['user_id'].unique())
    
    all_users = list(all_users)
    print(f"ðŸ‘¥ Total unique users across all datasets: {len(all_users)}")
    

    np.random.shuffle(all_users)
    user_splits = np.array_split(all_users, num_devices)
    

    device_data = []
    
    for device_id, device_users in enumerate(user_splits):
        print(f"\nðŸ“± Creating Device {device_id + 1} data...")
        device_combined_data = []
        

        for dataset_idx, dataset in enumerate(all_datasets):

            device_subset = dataset[dataset['user_id'].isin(device_users)]
            
            if not device_subset.empty:
                print(f"  ðŸ“Š {dataset_names[dataset_idx]}: {len(device_subset)} interactions")
                device_combined_data.append(device_subset)
        

        if device_combined_data:
            combined = pd.concat(device_combined_data, ignore_index=True)
            device_data.append(combined)
            print(f"  âœ… Device {device_id + 1}: {len(combined)} total interactions from {len(device_combined_data)} sources")
        else:
            print(f"  âš ï¸  Device {device_id + 1}: No data assigned")
    
    return device_data

def create_id_mappings(data):

    unique_users = sorted(data['user_id'].unique())
    unique_items = sorted(data['item_id'].unique())
    

    user_to_idx = {user_id: idx for idx, user_id in enumerate(unique_users)}
    item_to_idx = {item_id: idx for idx, item_id in enumerate(unique_items)}
    

    idx_to_user = {idx: user_id for user_id, idx in user_to_idx.items()}
    idx_to_item = {idx: item_id for item_id, idx in item_to_idx.items()}
    
    return user_to_idx, item_to_idx, idx_to_user, idx_to_item

def apply_id_mappings(data, user_to_idx, item_to_idx):

    data_mapped = data.copy()
    data_mapped['user_id'] = data_mapped['user_id'].map(user_to_idx)
    data_mapped['item_id'] = data_mapped['item_id'].map(item_to_idx)
    

    if data_mapped['user_id'].isnull().any():
        print("âš ï¸ Warning: Some user_ids couldn't be mapped!")
    if data_mapped['item_id'].isnull().any():
        print("âš ï¸ Warning: Some item_ids couldn't be mapped!")
    

    data_mapped = data_mapped.dropna(subset=['user_id', 'item_id'])
    

    data_mapped['user_id'] = data_mapped['user_id'].astype(int)
    data_mapped['item_id'] = data_mapped['item_id'].astype(int)
    
    return data_mapped

def calculate_apple_business_impact(accuracy_improvement, user_base=1_800_000_000):


    services_revenue = 78_000_000_000
    

    arpu_services = services_revenue / user_base 
    

    engagement_revenue_multiplier = 0.3
    

    revenue_lift = (accuracy_improvement / 100) * engagement_revenue_multiplier * services_revenue
    
    return {
        'accuracy_improvement': f"{accuracy_improvement}%",
        'projected_revenue_lift': f"${revenue_lift:,.0f}",
        'user_base': f"{user_base:,}",
        'arpu_increase': f"${(revenue_lift/user_base):.2f}"
    }

def calculate_advanced_privacy_score(num_devices, data_locality=True, differential_privacy=False):

    base_score = 7.0
    

    device_bonus = min(np.log10(num_devices) * 1.5, 2.0)
    

    locality_bonus = 1.5 if data_locality else 0.0
    

    dp_bonus = 1.0 if differential_privacy else 0.0
    

    encryption_bonus = 0.5
    
    total_score = min(base_score + device_bonus + locality_bonus + dp_bonus + encryption_bonus, 10.0)
    
    return {
        'total_score': round(total_score, 1),
        'breakdown': {
            'base_privacy': base_score,
            'device_distribution': round(device_bonus, 1),
            'data_locality': locality_bonus,
            'differential_privacy': dp_bonus,
            'encryption': encryption_bonus
        }
    }


def train_local_model(model, device_data, epochs=5):

    if len(device_data) == 0:
        print("âš ï¸ Warning: Empty device data, skipping training")
        return model.state_dict()
    

    print(f"Device data user_id range: {device_data['user_id'].min()} to {device_data['user_id'].max()}")
    print(f"Device data item_id range: {device_data['item_id'].min()} to {device_data['item_id'].max()}")
    
    optimizer = optim.Adam(model.parameters(), lr=0.01)
    criterion = nn.MSELoss()
    
    model.train()
    for epoch in range(epochs):

        user_ids = torch.tensor(device_data['user_id'].values, dtype=torch.long)
        item_ids = torch.tensor(device_data['item_id'].values, dtype=torch.long)
        ratings = torch.tensor(device_data['rating'].values, dtype=torch.float32)
        

        if user_ids.max() >= model.user_embedding.num_embeddings:
            print(f"âŒ User ID {user_ids.max()} exceeds model capacity {model.user_embedding.num_embeddings}")
            raise ValueError("User ID out of range")
        
        if item_ids.max() >= model.item_embedding.num_embeddings:
            print(f"âŒ Item ID {item_ids.max()} exceeds model capacity {model.item_embedding.num_embeddings}")
            raise ValueError("Item ID out of range")
        
        optimizer.zero_grad()
        predictions = model(user_ids, item_ids)
        predictions = predictions.squeeze()
        targets = ratings.squeeze()
        
        loss = criterion(predictions, targets)
        loss.backward()
        optimizer.step()
    
    return model.state_dict()


def fedavg(global_model, device_weights):

    global_weights = {name: torch.zeros_like(param.data) for name, param in global_model.named_parameters()}


    for device_weight in device_weights:
        for name, param in device_weight.items():
            if name in global_weights: 
                global_weights[name] += param
            else:
                raise KeyError(f"Parameter {name} not found in global model weights.")


    num_devices = len(device_weights)
    for name, param in global_weights.items():
        global_weights[name] /= num_devices
    

    with torch.no_grad():
        for name, param in global_model.named_parameters():
            if name in global_weights:
                param.copy_(global_weights[name])
            else:
                raise KeyError(f"Parameter {name} not found in averaged weights.")
    
    return global_model

def calculate_privacy_score(num_devices, data_locality=True, encryption=True):

    base_score = 7.0
    

    device_bonus = min(num_devices * 0.2, 2.0)
    

    locality_bonus = 1.0 if data_locality else 0.0
    

    encryption_bonus = 0.5 if encryption else 0.0
    
    total_score = min(base_score + device_bonus + locality_bonus + encryption_bonus, 10.0)
    return round(total_score, 1)

def simulate_business_impact(num_users, accuracy_improvement):

    revenue_per_user = 15.0

    total_revenue = num_users * revenue_per_user
    revenue_protection = total_revenue * (accuracy_improvement / 100)
    
    return {
        'total_users': num_users,
        'accuracy_improvement': accuracy_improvement,
        'annual_revenue_protection': revenue_protection,
        'revenue_per_user': revenue_per_user
    }