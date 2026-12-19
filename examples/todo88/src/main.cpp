#include <iostream>
#include <vector>
#include <string>

#include "task.h"

using std::cout;
using std::endl;
using std::cin;
using std::vector;
using std::string;

int main(){
	vector<Task> task_list;
    bool app_running = true;
    char input_cmd;
    string task_title, task_desc;


	cout << "///---TO-DO Manager---///" << endl;
    cout << "\n-------------------------------\n";
    cout << "[C] Create a Task\n[V] View a Task\n[S] Show All Tasks\n[Q] Quit\n";
    cout << "\n-------------------------------\n";

    while(app_running){

        cin >> input_cmd;

        switch(input_cmd){
            case 'C':{
                cout << "Create a Task" << endl;

                cout << "Task Title: ";
                cin.ignore();
                getline(cin, task_title);

                cout << "Task Description: ";
                getline(cin, task_desc);

                Task task(task_title, task_desc);
                task_list.push_back(task);

                cout << "New task created successfully!" << endl;
                break;
            }

            case 'V':{
                cout << "View a Task" << endl;

                bool found = false;

                if(!task_list.empty()){
                    cout << "Enter Task Title: ";
                    cin.ignore();
                    getline(cin, task_title);

                    for(const auto& task : task_list){
                        if(task_title == task.title){
                            found = true;

                            cout << "Task Found!" << endl;
                            cout << "Task ID: " << task.task_id << endl;
                            cout << "Task Title: " << task.title << endl;
                            cout << "Task Description: " << task.description << endl;
                            cout << "Status: " << (task.is_complete ? "Done" : "Ongoing") << endl;
                            break;
                        }
                    }
                    if(!found){
                        cout << "No such task exists." << endl;
                    }
                }
                else{
                    cout << "No existing tasks." << endl;
                }
                break;
            }

            case 'S':{
                cout << "Showing all tasks..." << endl;
                show_tasks(task_list);
                break;
            }

            case 'Q':{
                cout << "Bye." << endl;
                app_running = false;
                break;
            }

            default:{
                cout << "No command applicable, try again.\n";
                break;
            }
        }
    }

	return 0;
}
