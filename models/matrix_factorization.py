import torch
import torch.nn as nn


class MatrixFactorizationModel(nn.Module):
    def __init__(self, num_users, num_items, embedding_dim=8):
        super(MatrixFactorizationModel, self).__init__()
        self.num_users = num_users 
        self.num_items = num_items
        self.user_embedding = nn.Embedding(num_users, embedding_dim)
        self.item_embedding = nn.Embedding(num_items, embedding_dim)

    def forward(self, user_ids, item_ids):
        user_vecs = self.user_embedding(user_ids)
        item_vecs = self.item_embedding(item_ids)
        return (user_vecs * item_vecs).sum(dim=1)

