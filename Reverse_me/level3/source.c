#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void no(void)
{
    puts("Nope.");
    exit(1);
}

void ok(void)
{
    puts("Good job.");
}

int main(void)
{
    char input[24] = {0};
    char decoded[9] = {0};
    char number[4] = {0};

    int input_index = 2;
    int decoded_index = 1;

    printf("Please enter key: ");

    if (scanf("%23s", input) != 1)
        no();

    if (input[1] != '2')
        no();

    if (input[0] != '4')
        no();

    decoded[0] = '*';

    while (strlen(decoded) < 8 && input_index < strlen(input))
    {
        number[0] = input[input_index];
        number[1] = input[input_index + 1];
        number[2] = input[input_index + 2];
        number[3] = '\0';

        decoded[decoded_index] = (char)atoi(number);

        input_index += 3;
        decoded_index++;
    }

    decoded[decoded_index] = '\0';

    if (strcmp(decoded, "********") != 0)
        no();

    ok();

    return 0;
}