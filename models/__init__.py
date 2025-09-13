import torch as nn
import torch.nn as nn

class MatrixFactorization(nn.Module):
        def __init__(self, num_users, num_items, embedding_dim):
                super().__init__()
                self.user_embeddings = nn.Embedding(num_users, embedding_dim)
                self.item_embeddings = nn.Embedding(num_items, embedding_dim)
        
        def forward(self, user_ids, item_ids):
                user_embeds = self.user_embeddings(user_ids)
                item_embeds = self.item_embeddings(item_ids)
                return torch.sum