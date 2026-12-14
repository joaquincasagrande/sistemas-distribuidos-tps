#include <iostream>
#include <string>
#include <cstring>
#include <iomanip>
#include <unistd.h>
#include <arpa/inet.h>

#define PUERTO 8080

int main(int argc, char *argv[])
{
    if (argc < 4)
    {
        std::cerr << "Uso: ./esclavo <id_pc> <ip_maestro> <reloj_inicial_en_minutos>\n";
        return 1;
    }

    int id_pc = std::stoi(argv[1]);
    const char *ip_maestro = argv[2];
    double reloj_local = std::stod(argv[3]);

    int sock = socket(AF_INET, SOCK_STREAM, 0);
    sockaddr_in serv_addr{};
    serv_addr.sin_family = AF_INET;
    serv_addr.sin_port = htons(PUERTO);
    inet_pton(AF_INET, ip_maestro, &serv_addr.sin_addr);

    if (connect(sock, (struct sockaddr *)&serv_addr, sizeof(serv_addr)) < 0)
    {
        perror("Error al conectar con el maestro");
        return 1;
    }

    std::cout << std::fixed << std::setprecision(2);
    std::cout << "=== NODO ESCLAVO (COMPUTADORA " << id_pc << ") ===\n";
    std::cout << "Reloj local inicial: " << reloj_local << " min\n";

    char buffer[128] = {0};
    int bytes = recv(sock, buffer, sizeof(buffer) - 1, 0);
    double hora_maestro = std::stod(std::string(buffer, bytes));
    double diferencia = reloj_local - hora_maestro;

    std::cout << "[Red] Hora recibida del maestro: " << hora_maestro << " min\n";
    std::cout << "[Calculo] Diferencia enviada: " << (diferencia >= 0 ? "+" : "") << diferencia << " min\n";

    std::string msg_diff = std::to_string(diferencia);
    send(sock, msg_diff.c_str(), msg_diff.size(), 0);

    memset(buffer, 0, sizeof(buffer));
    bytes = recv(sock, buffer, sizeof(buffer) - 1, 0);
    if (bytes > 0)
    {
        double ajuste = std::stod(std::string(buffer, bytes));
        reloj_local += ajuste;
        std::cout << "[Ajuste] Correccion recibida: " << (ajuste >= 0 ? "+" : "") << ajuste << " min\n";
        std::cout << "[Resultado] Nuevo reloj sincronizado: " << reloj_local << " min\n";
    }

    close(sock);
    return 0;
}