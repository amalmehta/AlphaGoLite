# AlphaGo Lite

A 9×9 Go engine built on the AlphaGo Zero algorithm. It taught itself from scratch through self-play on one laptop. Play it as a Mac app or **[in your browser](https://amalmehta.github.io/AlphaGoLite/)**, and watch what it's thinking as it plays.

![Playing against AlphaGo Lite, with its search shown on the board](docs/images/play.png)

| Watch it play itself | See how it learned |
|---|---|
| ![AI vs AI replay](docs/images/watch.png) | ![Training dashboard](docs/images/training-view.png) |

![Generation 107 against earlier generations and GNU Go, and the training losses over 107 generations](docs/images/training-107.png)

The website runs generation 107. At 400 simulations a move it won 32 of 40 games against GNU Go 3.8 at that program's weakest level; generation 44, which the Mac app still runs, lost all 40. Every result is in [`trainer/results/v2/`](trainer/results/v2/).

```mermaid
flowchart LR
    A[Self-play<br/>MCTS + network] -->|games| B[Train<br/>policy + value]
    B -->|new network| C[Evaluate<br/>vs previous]
    C --> A
    B -->|Core ML| D[AlphaGo Lite.app<br/>Play · AI vs AI · Training]
    B -->|ONNX| E[Website<br/>same features, in the browser]
```

## Links

- [Play in your browser](https://amalmehta.github.io/AlphaGoLite/)
- [Instructions](docs/INSTRUCTIONS.md): build and run the app, how to play, how to retrain
- [System design](docs/SYSTEM-DESIGN.md): architecture, flows, decisions, limits
- [File structure](docs/FILE-STRUCTURE.md): what's where
