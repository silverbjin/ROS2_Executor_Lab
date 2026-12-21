"""Student exercise stubs (TODO-2/TODO-3). Core nodes stay runnable so
the baseline demos work before the exercises are completed."""


def compute_stop_distance_exercise(v, decel):
    """TODO-3: implement the P03 section 4 boundary contract.

    v is a speed magnitude, decel a deceleration magnitude.
    Negative speed, decel <= 0, NaN and infinity raise ValueError.
    """
    raise NotImplementedError("TODO-3: implement compute_stop_distance")


def safe_stop_on_fault(publish_cmd, log_error, fault):
    """TODO-2: publish the stop command first, then log the error.

    publish_cmd(speed) and log_error(message) are callables; fault is
    the caught exception. Return True when the stop was published.
    """
    raise NotImplementedError("TODO-2: implement the safety stop path")
