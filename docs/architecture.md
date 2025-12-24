# Interactive Analysis tool
This is a tool to provide interactive interface to explore data. We will have a more manual sql interface as well as a text based approach which uses a local llm **Gemma 3** for converting text to SQL which will be run to explore the data.

# The different windows

## Entry screen
┌───────────────────────────────────────────────────────────────────────────────────────────┐
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                      ┌─────────────────────────────────────────┐                          │
│                      │  Select  file ...                       │                          │
│                      └─────────────────────────────────────────┘                          │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
└───────────────────────────────────────────────────────────────────────────────────────────┘

## SQL Screen
┌───────────────────────────────────────────────────────────────────────────────────────────┐
│                                                                                           │
│                                                                                           │
│    SQL MODE                                                                               │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│     ┌────────────────────────────────────────────────────────────────────────────┐        │
│     │  Sql qurey...                                                              │        │
│     └────────────────────────────────────────────────────────────────────────────┘        │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│     ┌─────────┬────────────────────┬─────────────────────────┬───────────────────────┐    │
│     │ID       │ Column 1           │ Column 2                │ Column 3              │    │
│     ┼─────────┼────────────────────┼─────────────────────────┼───────────────────────┼    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     └─────────┴────────────────────┴─────────────────────────┴───────────────────────┘    │
│                                                                                           │
│                                                                                           │
└───────────────────────────────────────────────────────────────────────────────────────────┘
## Agent Screen
┌───────────────────────────────────────────────────────────────────────────────────────────┐
│                                                                                           │
│                                                                                           │
│    AGENT MODE                                                                             │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│     ┌────────────────────────────────────────────────────────────────────────────┐        │
│     │  Text qurey...                                                             │        │
│     └────────────────────────────────────────────────────────────────────────────┘        │
│                                                                                           │
│                                                                                           │
│                                                                                           │
│     ┌─────────┬────────────────────┬─────────────────────────┬───────────────────────┐    │
│     │ID       │ Column 1           │ Column 2                │ Column 3              │    │
│     ┼─────────┼────────────────────┼─────────────────────────┼───────────────────────┼    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     │         │                    │                         │                       │    │
│     └─────────┴────────────────────┴─────────────────────────┴───────────────────────┘    │
│                                                                                           │
│                                                                                           │
└───────────────────────────────────────────────────────────────────────────────────────────┘

## Transitions
On start up the Entry screen is presented. We get file picker to choose the csv file.
Then we enter into Agent Screen 
    - If we press i we can start entering our query
        - once we have pressed i we can only exit the text prompt if we press esc
        - press enter to submit
    - if press tab we go to sql screen
SQL Screen 
    - If we press i we can start entering our query
        - once we have pressed i we can only exit the text prompt if we press esc
        - press enter to submit
    - if press tab we go to agent screen

The table generation can be direct output from polars dataframe.

# Development 
## Language
Python
## Packages
TUI - textual
local llm framework - mlx
local llm - gemma 3 270m
Dataframe - polars
File picker - https://github.com/davep/textual-fspicker

# Features
### style guide
    - Center all the widgets and text
## Entry screen
    - Press esc to exit in this screen
    - Press i to start typing the location of the file
    - it consists of a text box which is a file picker, the file name is used to load the csv into a dataframe.
    - the file picker has drop down with a suggestions of address to explore
## SQL screen 
    - sql input is taken and processed on the polars data frame
    - press r to reset the query and give the original dataframe
## Agent screen
    - text input is taken, it is then sent to the llm to be converted into a sql query which is then executed on the dataframe
    - second text input which appears contianing the sql query generated, which is editable and can be run as well.
    - press r to reset the query and give the original dataframe

## Global feautre
when not typing in the text boxes
    - press q to exit
    - f going to file picker