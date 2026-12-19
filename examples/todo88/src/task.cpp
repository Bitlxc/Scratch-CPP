#include <iostream>
#include <vector>

#include "task.h"

using std::cout;
using std::endl;
using std::vector;

int Task::next_id = 1;

void Task::mark_as_done(){
	is_complete = true;
}

void show_tasks(const vector<Task>& task_list){
	for(const auto& task : task_list){
        cout << "\nTask ID: " << task.task_id << endl;
		cout << "Title: " << task.title << endl;
		cout << "Description: " << task.description << endl;
		cout << "Status: " << (task.is_complete ? "Done" : "Ongoing") << endl;
		cout << "\n----------------------------------------\n";
	}
}
