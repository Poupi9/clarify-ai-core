"""The five emotion classes, shared by preprocessing, training and the API."""

ID2LABEL = {
    0: "JOY_AFFECTION",
    1: "SADNESS_PAIN",
    2: "ANGER_HOSTILITY",
    3: "FEAR_ANXIETY",
    4: "COMPLEX_SURPRISE",
}

LABEL2ID = {label: index for index, label in ID2LABEL.items()}
