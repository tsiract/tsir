extends Control

var score: int = 0

@onready var score_label: Label = $Layout/Score

func _ready() -> void:
	$Layout/AddPoint.pressed.connect(_on_add_point_pressed)
	_update_score()

func _on_add_point_pressed() -> void:
	score += 1
	_update_score()

func _update_score() -> void:
	score_label.text = "Score: %d" % score
