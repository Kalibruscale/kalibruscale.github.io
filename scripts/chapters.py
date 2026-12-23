"""Editorial source index for the six interactive By the Numbers guides."""

from guides.pretraining import guide as pretraining
from guides.optimizers import guide as optimizers
from guides.tokenizers import guide as tokenizers
from guides.attention import guide as attention
from guides.post_training import guide as post_training
from guides.dragon import guide as dragon

chapters = [
    pretraining,
    optimizers,
    tokenizers,
    attention,
    post_training,
    dragon,
]
