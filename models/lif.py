from spikingjelly.activation_based import neuron, surrogate


def make_lif(beta=0.5, vth=0.5):
    # paper uses leak factor beta; SpikingJelly wants tau = 1 / (1 - beta)
    tau = 1.0 / (1.0 - min(beta, 0.999))
    return neuron.LIFNode(
        tau=tau,
        v_threshold=vth,
        v_reset=0.0,
        surrogate_function=surrogate.Sigmoid(alpha=4.0),  # SuperSpike-ish
        detach_reset=True,
        step_mode="m",
    )
