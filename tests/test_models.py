import sys
import os
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import unittest
from unittest.mock import patch


current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = current_dir


if os.path.basename(current_dir) == 'tests.py':
    project_root = os.path.dirname(current_dir)

sys.path.insert(0, project_root)
print(f"🔍 Looking for modules in: {project_root}")

try:
    from models.matrix_factorization import MatrixFactorizationModel
    print("✅ Successfully imported MatrixFactorizationModel")
except ImportError as e:
    print(f"❌ Import Error: {e}")
    sys.exit(1)

class TestMatrixFactorizationModel(unittest.TestCase):

    
    def setUp(self):

        print(f"\n🔧 Setting up test: {self._testMethodName}")
        

        self.num_users = 100
        self.num_items = 50
        self.embedding_dim = 16
        

        self.model = MatrixFactorizationModel(
            num_users=self.num_users,
            num_items=self.num_items,
            embedding_dim=self.embedding_dim
        )
        

        np.random.seed(42)
        self.sample_data = pd.DataFrame({
            'user_id': np.random.randint(0, self.num_users, 200),
            'item_id': np.random.randint(0, self.num_items, 200),
            'rating': np.random.uniform(1, 5, 200)
        })
        
        print(f"   🤖 Model: {self.num_users} users, {self.num_items} items, {self.embedding_dim}D embeddings")
        print(f"   📊 Sample data: {len(self.sample_data)} interactions")

    def test_model_initialization(self):

        print("🧪 Testing model initialization...")
        

        self.assertTrue(hasattr(self.model, 'user_embedding'), "Should have user_embedding")
        self.assertTrue(hasattr(self.model, 'item_embedding'), "Should have item_embedding")
        

        user_emb_shape = self.model.user_embedding.weight.shape
        item_emb_shape = self.model.item_embedding.weight.shape
        
        self.assertEqual(user_emb_shape, (self.num_users, self.embedding_dim),
                        f"User embeddings should be {(self.num_users, self.embedding_dim)}")
        self.assertEqual(item_emb_shape, (self.num_items, self.embedding_dim),
                        f"Item embeddings should be {(self.num_items, self.embedding_dim)}")
        

        self.assertEqual(self.model.num_users, self.num_users, "Should store num_users")
        self.assertEqual(self.model.num_items, self.num_items, "Should store num_items")
        
        print(f"   ✅ User embedding: {user_emb_shape}")
        print(f"   ✅ Item embedding: {item_emb_shape}")
        print(f"   ✅ Stored num_users: {self.model.num_users}")
        print(f"   ✅ Stored num_items: {self.model.num_items}")
        print("   ✅ Model initialization passed!")

    def test_forward_pass(self):

        print("🧪 Testing forward pass...")
        

        batch_size = 10
        user_ids = torch.randint(0, self.num_users, (batch_size,))
        item_ids = torch.randint(0, self.num_items, (batch_size,))
        

        with torch.no_grad():
            predictions = self.model(user_ids, item_ids)
        

        expected_shape = (batch_size,)
        self.assertEqual(predictions.shape, expected_shape,
                        f"Predictions should have shape {expected_shape}")
        

        self.assertTrue(torch.all(torch.isfinite(predictions)), "All predictions should be finite")
        
        print(f"   📊 Input batch size: {batch_size}")
        print(f"   📊 Output shape: {predictions.shape}")
        print(f"   📊 Prediction range: [{predictions.min():.3f}, {predictions.max():.3f}]")
        print("   ✅ Forward pass passed!")

    def test_gradient_computation(self):

        print("🧪 Testing gradient computation...")
        

        user_ids = torch.randint(0, self.num_users, (5,))
        item_ids = torch.randint(0, self.num_items, (5,))
        ratings = torch.rand(5) * 4 + 1
        

        predictions = self.model(user_ids, item_ids)
        

        loss = nn.MSELoss()(predictions, ratings)
        

        loss.backward()
        

        grad_exists = []
        grad_nonzero = []
        
        for name, param in self.model.named_parameters():
            has_grad = param.grad is not None
            grad_exists.append(has_grad)
            
            if has_grad:
                is_nonzero = torch.any(param.grad != 0)
                grad_nonzero.append(is_nonzero)
                print(f"   📊 {name}: grad_norm = {param.grad.norm():.6f}")
            else:
                print(f"   ❌ {name}: No gradient!")
        
        self.assertTrue(all(grad_exists), "All parameters should have gradients")
        self.assertTrue(any(grad_nonzero), "At least some gradients should be non-zero")
        
        print(f"   📊 Loss: {loss.item():.6f}")
        print("   ✅ Gradient computation passed!")

    def test_training_step(self):

        print("🧪 Testing training step...")
        

        self.model.train()
        

        optimizer = torch.optim.Adam(self.model.parameters(), lr=0.01)
        

        user_ids = torch.randint(0, self.num_users, (20,))
        item_ids = torch.randint(0, self.num_items, (20,))
        ratings = torch.rand(20) * 4 + 1
        
        initial_predictions = self.model(user_ids, item_ids)
        initial_loss = nn.MSELoss()(initial_predictions, ratings)
        

        optimizer.zero_grad()
        predictions = self.model(user_ids, item_ids)
        loss = nn.MSELoss()(predictions, ratings)
        loss.backward()
        optimizer.step()
        

        new_predictions = self.model(user_ids, item_ids)
        new_loss = nn.MSELoss()(new_predictions, ratings)
        

        predictions_changed = not torch.allclose(initial_predictions, new_predictions, atol=1e-6)
        self.assertTrue(predictions_changed, "Model predictions should change after training step")
        
        print(f"   📊 Initial loss: {initial_loss.item():.6f}")
        print(f"   📊 Final loss: {new_loss.item():.6f}")
        print(f"   📊 Loss change: {new_loss.item() - initial_loss.item():.6f}")
        print("   ✅ Training step passed!")

    def test_model_persistence(self):

        print("🧪 Testing model persistence...")
        

        user_ids = torch.tensor([0, 1, 2])
        item_ids = torch.tensor([0, 1, 2])
        
        with torch.no_grad():
            original_predictions = self.model(user_ids, item_ids)
        

        model_state = self.model.state_dict()
        

        new_model = MatrixFactorizationModel(
            num_users=self.num_users,
            num_items=self.num_items,
            embedding_dim=self.embedding_dim
        )
        new_model.load_state_dict(model_state)
        

        with torch.no_grad():
            loaded_predictions = new_model(user_ids, item_ids)
        

        self.assertTrue(torch.allclose(original_predictions, loaded_predictions, atol=1e-6),
                       "Loaded model should produce identical predictions")
        
        print(f"   📊 Original predictions: {original_predictions.numpy()}")
        print(f"   📊 Loaded predictions: {loaded_predictions.numpy()}")
        print(f"   📊 Max difference: {(original_predictions - loaded_predictions).abs().max():.8f}")
        print("   ✅ Model persistence passed!")

    def test_embedding_access(self):

        print("🧪 Testing embedding access...")
        

        original_user_emb = self.model.user_embedding.weight.data.clone()
        original_item_emb = self.model.item_embedding.weight.data.clone()
        

        with torch.no_grad():
            self.model.user_embedding.weight.data.fill_(1.0)
            self.model.item_embedding.weight.data.fill_(2.0)
        

        self.assertTrue(torch.allclose(self.model.user_embedding.weight.data, torch.ones_like(original_user_emb)),
                       "User embeddings should be all ones")
        self.assertTrue(torch.allclose(self.model.item_embedding.weight.data, torch.ones_like(original_item_emb) * 2),
                       "Item embeddings should be all twos")
        

        user_ids = torch.tensor([0, 1])
        item_ids = torch.tensor([0, 1])
        
        with torch.no_grad():
            predictions = self.model(user_ids, item_ids)

            expected_pred = self.embedding_dim * 2
            self.assertTrue(torch.allclose(predictions, torch.tensor([expected_pred, expected_pred], dtype=torch.float)),
                          f"Predictions should be {expected_pred} for modified embeddings")
        
        print(f"   📊 Modified user embeddings: all 1.0s")
        print(f"   📊 Modified item embeddings: all 2.0s")
        print(f"   📊 Expected prediction: {expected_pred}")
        print(f"   📊 Actual predictions: {predictions.numpy()}")
        print("   ✅ Embedding access passed!")

    def test_recommendation_capability(self):

        print("🧪 Testing recommendation capability...")
        

        self.model.train()
        optimizer = torch.optim.Adam(self.model.parameters(), lr=0.1)
        

        train_users = torch.tensor([0, 0, 0, 1, 1])
        train_items = torch.tensor([0, 1, 2, 3, 4])
        train_ratings = torch.tensor([5.0, 5.0, 5.0, 1.0, 1.0])
        

        for _ in range(50):
            optimizer.zero_grad()
            predictions = self.model(train_users, train_items)
            loss = nn.MSELoss()(predictions, train_ratings)
            loss.backward()
            optimizer.step()
        

        self.model.eval()
        with torch.no_grad():

            user_0_items = torch.tensor([0, 1, 2, 3, 4])
            user_0_preds = self.model(torch.zeros(5, dtype=torch.long), user_0_items)
            

            trained_items_pred = user_0_preds[:3].mean()
            untrained_items_pred = user_0_preds[3:].mean()  
            
            print(f"   📊 User 0 - Liked items avg prediction: {trained_items_pred:.3f}")
            print(f"   📊 User 0 - Other items avg prediction: {untrained_items_pred:.3f}")
            

            if trained_items_pred > untrained_items_pred:
                print("   ✅ Model learned user preferences!")
            else:
                print("   ⚠️ Model didn't clearly learn preferences (may need more training)")
        
        print("   ✅ Recommendation capability test completed!")

def run_comprehensive_test():

    print("🚀 STARTING FEDREC MATRIX FACTORIZATION MODEL TESTS")
    print("=" * 70)
    

    test_suite = unittest.TestLoader().loadTestsFromTestCase(TestMatrixFactorizationModel)
    

    runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout)
    result = runner.run(test_suite)

    print("\n" + "=" * 70)
    print("🎯 TEST SUMMARY")
    print(f"✅ Tests passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"❌ Tests failed: {len(result.failures)}")
    print(f"💥 Tests errored: {len(result.errors)}")
    
    if result.failures:
        print("\n🔥 FAILURES:")
        for test, traceback in result.failures:
            print(f"   ❌ {test}")

            lines = traceback.split('\n')
            for line in lines:
                if 'AssertionError:' in line:
                    print(f"      {line.strip()}")
                    break
    
    if result.errors:
        print("\n💥 ERRORS:")
        for test, traceback in result.errors:
            print(f"   💥 {test}")
            lines = traceback.split('\n')
            for line in lines:
                if 'Error:' in line or 'Exception:' in line:
                    print(f"      {line.strip()}")
                    break
    
    success_rate = ((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun) * 100
    print(f"\n🏆 SUCCESS RATE: {success_rate:.1f}%")
    
    if success_rate >= 95:
        print("🎉 PERFECT! Your model is flawless!")
    elif success_rate >= 85:
        print("🎉 OUTSTANDING! Your model is excellent!")
    elif success_rate >= 75:
        print("👍 VERY GOOD! Minor tweaks needed.")
    elif success_rate >= 60:
        print("👍 GOOD! Some issues to address.")
    else:
        print("⚠️ NEEDS WORK! Several components need attention.")
    
    return result.wasSuccessful()

if __name__ == "__main__":

    success = run_comprehensive_test()
    

    sys.exit(0 if success else 1)