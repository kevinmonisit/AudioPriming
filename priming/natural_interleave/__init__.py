"""natural_interleave: cut timed Spanish transcripts into natural chunks for priming.

Standalone (standard library only); see priming/docs/chunking.md for the algorithm.
"""
from .segmenter import LEVELS, Chunk, Weights, segment
from .syllables import syllables

__all__ = ["segment", "syllables", "Chunk", "Weights", "LEVELS"]
