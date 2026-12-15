#include <stdio.h>
#include <stdlib.h>
#include "calcular.h"

int main(int argc, char **argv) {
    char *host;
    CLIENT *sv;
    int *res;

    if (argc < 2) {
        printf("Uso: %s <host>\n", argv[0]);
        exit(1);
    }

    host = argv[1];
    sv = clnt_create(host, CALCULAR, UNO, "tcp");
    if (sv == NULL) {
        clnt_pcreateerror(host);
        exit(1);
    }

    res = sumar_1(5, 2, sv);
    if (res == NULL) {
        clnt_perror(sv, "call failed");
        exit(1);
    }
    printf("5 + 2 = %d\n", *res);

    res = restar_1(5, 2, sv);
    if (res == NULL) {
        clnt_perror(sv, "call failed");
        exit(1);
    }
    printf("5 - 2 = %d\n", *res);

    clnt_destroy(sv);
    return 0;
}
