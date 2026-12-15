#include <stdio.h>
#include "calcular.h"

int * sumar_1_svc(int a, int b, struct svc_req *rqstp) {
    static int r;
    r = a + b;
    printf("[Servidor] sumar(%d, %d) = %d\n", a, b, r);
    return (&r);
}

int * restar_1_svc(int a, int b, struct svc_req *rqstp) {
    static int r;
    r = a - b;
    printf("[Servidor] restar(%d, %d) = %d\n", a, b, r);
    return (&r);
}

int * multiplicar_1_svc(int a, int b, struct svc_req *rqstp) {
    static int r;
    r = a * b;
    printf("[Servidor] multiplicar(%d, %d) = %d\n", a, b, r);
    return (&r);
}
