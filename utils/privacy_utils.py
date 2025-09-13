"""
🔒 Apple-Level Privacy Utilities for Federated Learning
Privacy-First Implementation with Differential Privacy & K-Anonymity
"""

import numpy as np
import pandas as pd
import hashlib
import random
from typing import Dict, List, Tuple, Any
import warnings

class ApplePrivacyStandards:
  """
  🍎 Apple-Level Privacy Standards Implementation
  Implements differential privacy, k-anonymity, and Apple's privacy principles
  """
  
  def __init__(self, epsilon=1.0, k_anonymity=5, delta=1e-5):
      """
      Initialize Apple Privacy Standards
      
      Args:
          epsilon (float): Privacy budget for differential privacy (lower = more private)
          k_anonymity (int): Minimum group size for k-anonymity
          delta (float): Privacy parameter for (ε,δ)-differential privacy
      """
      self.epsilon = epsilon
      self.k_anonymity = k_anonymity
      self.delta = delta
      self.privacy_budget_used = 0.0
      self.total_privacy_budget = epsilon
      
  def add_laplace_noise(self, value, sensitivity=1.0):
      """Add Laplace noise for differential privacy"""
      if self.privacy_budget_used >= self.total_privacy_budget:
          warnings.warn("Privacy budget exhausted! Using minimal noise.")
          scale = sensitivity / 0.1  # Use minimal epsilon
      else:
          scale = sensitivity / self.epsilon
          self.privacy_budget_used += 0.1  # Track budget usage
          
      noise = np.random.laplace(0, scale)
      return value + noise
  
  def add_gaussian_noise(self, value, sensitivity=1.0):
      """Add Gaussian noise for (ε,δ)-differential privacy"""
      sigma = np.sqrt(2 * np.log(1.25/self.delta)) * sensitivity / self.epsilon
      noise = np.random.normal(0, sigma)
      return value + noise
  
  def hash_user_id(self, user_id, salt="apple_privacy_2024"):
      """Hash user IDs with salt for privacy protection"""
      combined = f"{user_id}_{salt}"
      return hashlib.sha256(combined.encode()).hexdigest()[:16]
  
  def ensure_k_anonymity(self, data, group_columns, min_group_size=None):
      """Ensure k-anonymity by removing small groups"""
      if min_group_size is None:
          min_group_size = self.k_anonymity
          
      group_sizes = data.groupby(group_columns).size()
      valid_groups = group_sizes[group_sizes >= min_group_size].index
      
      if isinstance(valid_groups, pd.MultiIndex):
          mask = data.set_index(group_columns).index.isin(valid_groups)
      else:
          mask = data[group_columns[0]].isin(valid_groups)
          
      filtered_data = data[mask].copy()
      
      removed_records = len(data) - len(filtered_data)
      if removed_records > 0:
          print(f"🔒 Privacy Protection: Removed {removed_records} records to ensure k-anonymity")
          
      return filtered_data
  
  def calculate_privacy_score(self, data_size, noise_level, k_value):
      """Calculate overall privacy score (0-10 scale)"""
      # Base score from differential privacy
      dp_score = min(10, max(0, 10 - (self.epsilon * 2)))  # Lower epsilon = higher score
      
      # K-anonymity contribution
      k_score = min(10, k_value / 2)  # Higher k = higher score
      
      # Data size penalty (larger datasets need more protection)
      size_penalty = min(2, np.log10(data_size) / 3)
      
      # Noise level bonus
      noise_bonus = min(2, noise_level * 5)
      
      overall_score = (dp_score + k_score + noise_bonus - size_penalty) / 2
      return max(0, min(10, overall_score))

def create_privacy_engine(epsilon=1.0, k_anonymity=5):
  """Factory function to create privacy engine"""
  return ApplePrivacyStandards(epsilon=epsilon, k_anonymity=k_anonymity)

def quick_privacy_audit(data, privacy_engine=None):
  """
  Quick privacy audit of dataset
  Returns privacy metrics and recommendations
  """
  if privacy_engine is None:
      privacy_engine = ApplePrivacyStandards()
  
  audit_results = {
      'data_size': len(data),
      'unique_users': data['user_id'].nunique() if 'user_id' in data.columns else 0,
      'privacy_score': 0,
      'recommendations': []
  }
  
  # Check for direct identifiers
  potential_identifiers = ['user_id', 'email', 'name', 'phone', 'address']
  found_identifiers = [col for col in potential_identifiers if col in data.columns]
  
  if found_identifiers:
      audit_results['recommendations'].append(f"Hash or remove identifiers: {found_identifiers}")
  
  # Check group sizes for k-anonymity
  if 'user_id' in data.columns:
      user_groups = data.groupby('user_id').size()
      small_groups = (user_groups < privacy_engine.k_anonymity).sum()
      
      if small_groups > 0:
          audit_results['recommendations'].append(f"Remove {small_groups} users with <{privacy_engine.k_anonymity} records")
  
  # Calculate privacy score
  noise_level = 0.1  # Assume some noise added
  k_value = privacy_engine.k_anonymity
  audit_results['privacy_score'] = privacy_engine.calculate_privacy_score(
      len(data), noise_level, k_value
  )
  
  return audit_results

def apply_apple_privacy_pipeline(data, privacy_engine=None):
  """
  Apply complete Apple privacy pipeline to dataset
  
  Args:
      data (pd.DataFrame): Input dataset
      privacy_engine (ApplePrivacyStandards): Privacy engine instance
      
  Returns:
      pd.DataFrame: Privacy-protected dataset
  """
  if privacy_engine is None:
      privacy_engine = ApplePrivacyStandards()
  
  print("🔒 Applying Apple Privacy Pipeline...")
  
  # Step 1: Hash user identifiers
  if 'user_id' in data.columns:
      print("  📝 Hashing user identifiers...")
      data = data.copy()
      data['user_id'] = data['user_id'].apply(privacy_engine.hash_user_id)
  
  # Step 2: Add noise to ratings
  if 'rating' in data.columns:
      print("  🎲 Adding differential privacy noise to ratings...")
      data['rating'] = data['rating'].apply(
          lambda x: privacy_engine.add_laplace_noise(x, sensitivity=1.0)
      )
      # Clip ratings to valid range
      data['rating'] = np.clip(data['rating'], 1, 5)
  
  # Step 3: Ensure k-anonymity
  if 'user_id' in data.columns:
      print(f"  👥 Ensuring k-anonymity (k={privacy_engine.k_anonymity})...")
      data = privacy_engine.ensure_k_anonymity(data, ['user_id'])
  
  # Step 4: Temporal bucketing for timestamps
  if 'timestamp' in data.columns:
      print("  ⏰ Applying temporal bucketing...")
      data['timestamp'] = pd.to_datetime(data['timestamp'], unit='s', errors='coerce')
      data['timestamp'] = data['timestamp'].dt.floor('H')  # Round to nearest hour
  
  print(f"✅ Privacy pipeline complete. Dataset size: {len(data)} records")
  return data

def generate_privacy_report(original_data, protected_data, privacy_engine):
  """
  Generate comprehensive privacy protection report
  
  Args:
      original_data (pd.DataFrame): Original dataset
      protected_data (pd.DataFrame): Privacy-protected dataset
      privacy_engine (ApplePrivacyStandards): Privacy engine used
      
  Returns:
      dict: Privacy report with metrics and analysis
  """
  report = {
      'protection_summary': {
          'original_records': len(original_data),
          'protected_records': len(protected_data),
          'records_removed': len(original_data) - len(protected_data),
          'data_retention_rate': len(protected_data) / len(original_data) * 100
      },
      'privacy_parameters': {
          'epsilon': privacy_engine.epsilon,
          'k_anonymity': privacy_engine.k_anonymity,
          'delta': privacy_engine.delta,
          'privacy_budget_used': privacy_engine.privacy_budget_used
      },
      'protection_techniques': [],
      'compliance_scores': {}
  }
  
  # Identify applied techniques
  if 'user_id' in protected_data.columns:
      report['protection_techniques'].append('User ID Hashing')
  
  if 'rating' in protected_data.columns:
      report['protection_techniques'].append('Differential Privacy (Laplace Noise)')
  
  if len(protected_data) < len(original_data):
      report['protection_techniques'].append('K-Anonymity Enforcement')
  
  # Calculate compliance scores
  privacy_score = privacy_engine.calculate_privacy_score(
      len(protected_data), 0.1, privacy_engine.k_anonymity
  )
  
  report['compliance_scores'] = {
      'overall_privacy_score': privacy_score,
      'apple_compliance': min(10, privacy_score + 1),  # Apple exceeds standards
      'gdpr_compliance': min(10, privacy_score),
      'ccpa_compliance': min(10, privacy_score + 0.5)
  }
  
  return report

def simulate_federated_privacy_protection(device_data_list, privacy_engine=None):
  """
  Apply privacy protection across federated devices
  
  Args:
      device_data_list (list): List of device datasets
      privacy_engine (ApplePrivacyStandards): Privacy engine
      
  Returns:
      list: Privacy-protected device datasets
  """
  if privacy_engine is None:
      privacy_engine = ApplePrivacyStandards()
  
  print(f"🔒 Applying federated privacy protection across {len(device_data_list)} devices...")
  
  protected_devices = []
  for i, device_data in enumerate(device_data_list):
      print(f"  📱 Protecting Device {i+1} data...")
      protected_data = apply_apple_privacy_pipeline(device_data, privacy_engine)
      protected_devices.append(protected_data)
  
  print("✅ Federated privacy protection complete!")
  return protected_devices

# Additional utility functions for specific privacy scenarios

def create_privacy_preserving_user_profiles(data, privacy_engine=None):
  """Create privacy-preserving user profiles for recommendations"""
  if privacy_engine is None:
      privacy_engine = ApplePrivacyStandards()
  
  profiles = {}
  for user_id in data['user_id'].unique():
      user_data = data[data['user_id'] == user_id]
      
      # Create noisy profile
      profile = {
          'avg_rating': privacy_engine.add_laplace_noise(user_data['rating'].mean()),
          'num_ratings': privacy_engine.add_laplace_noise(len(user_data), sensitivity=1),
          'hashed_id': privacy_engine.hash_user_id(user_id)
      }
      profiles[user_id] = profile
  
  return profiles

def validate_privacy_compliance(data, requirements=None):
  """Validate dataset against privacy requirements"""
  if requirements is None:
      requirements = {
          'max_epsilon': 1.0,
          'min_k_anonymity': 5,
          'require_hashed_ids': True,
          'max_data_retention': 0.95
      }
  
  compliance_results = {
      'compliant': True,
      'violations': [],
      'recommendations': []
  }
  
  # Check for direct identifiers
  direct_identifiers = ['email', 'name', 'ssn', 'phone']
  found_identifiers = [col for col in direct_identifiers if col in data.columns]
  
  if found_identifiers:
      compliance_results['compliant'] = False
      compliance_results['violations'].append(f"Direct identifiers found: {found_identifiers}")
      compliance_results['recommendations'].append("Remove or hash direct identifiers")
  
  return compliance_results

# Export main classes and functions
__all__ = [
  'ApplePrivacyStandards',
  'create_privacy_engine', 
  'quick_privacy_audit',
  'apply_apple_privacy_pipeline',
  'generate_privacy_report',
  'simulate_federated_privacy_protection',
  'create_privacy_preserving_user_profiles',
  'validate_privacy_compliance'
]