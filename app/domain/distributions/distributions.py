from typing import Dict, List
from abc import ABC, abstractmethod

import numpy as np
from scipy.stats import binom, lognorm

class Distribution(ABC):
    @abstractmethod
    def get_distribution_parameters(self) -> Dict:
        """ Returns the list of parameters """

    @abstractmethod
    def get_distribution_description(self) -> str:
        """ Returns distribution definition """

    @abstractmethod
    def draw_distribution(self) -> List:
            """ Returns distribution definition """

class ZeroInflatedLognormal(Distribution):
    def __init__(self):
        self.parameters = {"p": "Probability of converting, converted will be evaluated with lognormal",
                           "mu": "Mean of log(price)",
                           "sigma": "Standard deviation of log (check)"
                           }
        self.description = "Model is Bernoulli + lognormal distribution"

    def get_distribution_parameters(self) -> Dict:
        return self.parameters

    def get_distribution_description(self):
        return self.description

    def draw_distribution(self, p, mu, sigma, n) -> List:
        x_max = lognorm.ppf(0.99, s=sigma, scale=np.exp(mu))
        x = np.linspace(0, x_max, 1000)
        y = p * lognorm.pdf(x, s=sigma, scale=np.exp(mu))
        return x, y