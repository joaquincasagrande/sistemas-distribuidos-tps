#include <stdio.h>
#include <stdlib.h>
#include "calcular.h"

int main(int argc, char **argv) {
    char *host;
    CLIENT *sv;
    int *res;
    int a = 8, b = 4;

    if (argc < 2) {
        printf("Uso: %s <host> [num1] [num2]\n", argv[0]);
        exit(1);
    }

    host = argv[1];
    if (argc >= 4) {
        a = atoi(argv[2]);
        b = atoi(argv[3]);
    }

    sv = clnt_create(host, CALCULAR, UNO, "tcp");
    if (sv == NULL) {
        clnt_pcreateerror(host);
        exit(1);
    }

    res = sumar_1(a, b, sv);
    if (res == NULL) { clnt_perror(sv, "sumar failed"); exit(1); }
    printf("%d + %d = %d\n", a, b, *res);

    res = restar_1(a, b, sv);
    if (res == NULL) { clnt_perror(sv, "restar failed"); exit(1); }
    printf("%d - %d = %d\n", a, b, *res);

    res = multiplicar_1(a, b, sv);
    if (res == NULL) { clnt_perror(sv, "multiplicar failed"); exit(1); }
    printf("%d * %d = %d\n", a, b, *res);

    clnt_destroy(sv);
    return 0;
}
