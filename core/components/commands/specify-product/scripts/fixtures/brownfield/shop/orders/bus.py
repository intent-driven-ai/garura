"""How the services tell each other what happened."""
SENT = []


def publish(topic, message):
    SENT.append((topic, message))
