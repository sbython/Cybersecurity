#include <stdio.h>
#include <string.h>

int main(int argc, char** argv, char** envp)
{
    char *passwod = "__stack_check";
    printf("Please enter key: ");
    char  input[100];
    scanf("%s", &input[0]);
    
    if (strcmp(input, passwod))
        printf("Nope.\n");
    else
        printf("Good job.\n");
    
    return 0;
}


