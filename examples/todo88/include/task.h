#pragma once

#include <string>
#include <vector>

struct Task{
    static int next_id;

    int task_id;
	std::string title;
	std::string description;
	bool is_complete = false;

	Task(std::string title, std::string description) : task_id(next_id++), title(title), description(description) {}

	void mark_as_done();
};

void show_tasks(const std::vector<Task>& task_list);
