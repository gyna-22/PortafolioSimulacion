from model import MonteCarloModel
from view import MonteCarloView
from controller import MonteCarloController

if __name__ == "__main__":
    model = MonteCarloModel()
    view = MonteCarloView()
    controller = MonteCarloController(model, view)
    controller.execute()
