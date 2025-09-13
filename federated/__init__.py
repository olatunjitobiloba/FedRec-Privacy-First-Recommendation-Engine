import torch

def fed_avg(models):
    aggregated_model = models[0]
    state_dicts = [model.state_dict() for model in models]

    avg_state_dict = {}
    for key in state_dicts[0]:
        avg_state_dict[key] = torch.mean(torch.stack([sd[key]for sd in  state_dicts]), dim=0) 
    
    aggregated_model.load_state_dict(avg_state_dict)
    return aggregated_model