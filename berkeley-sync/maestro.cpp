#include <iostream>
#include <vector>
#include <string>
#include <cstring>
#include <numeric>
#include <iomanip>
#include <unistd.h>
#include <arpa/inet.h>

#define PUERTO 8080
#define NUM_ESCLAVOS 2

int main(int argc, char *argv[])
{
    if (argc < 2)
    {
        std::cerr << "Uso: ./maestro <reloj_inicial_en_minutos>\n";
        return 1;
    }

    double reloj_maestro = std::stod(argv[1]);

    int server_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (server_fd == -1)
    {
        perror("Error al crear socket");
        return 1;
    }

    int opt = 1;
    setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));

    sockaddr_in direccion{};
    direccion.sin_family = AF_INET;
    direccion.sin_addr.s_addr = INADDR_ANY;
    direccion.sin_port = htons(PUERTO);

    if (bind(server_fd, (struct sockaddr *)&direccion, sizeof(direccion)) < 0)
    {
        perror("Error en bind");
        close(server_fd);
        return 1;
    }

    if (listen(server_fd, NUM_ESCLAVOS) < 0)
    {
        perror("Error en listen");
        close(server_fd);
        return 1;
    }

    std::cout << std::fixed << std::setprecision(2);
    std::cout << "=== NODO MAESTRO (COMPUTADORA 1) ===\n";
    std::cout << "Reloj local inicial: " << reloj_maestro << " min\n";
    std::cout << "Esperando conexion de " << NUM_ESCLAVOS << " computadoras esclavas...\n\n";

    std::vector<int> sockets_esclavos;
    for (int i = 0; i < NUM_ESCLAVOS; ++i)
    {
        sockaddr_in addr_cliente{};
        socklen_t len = sizeof(addr_cliente);
        int client_fd = accept(server_fd, (struct sockaddr *)&addr_cliente, &len);
        sockets_esclavos.push_back(client_fd);
        std::cout << "[Red] Esclavo #" << (i + 2) << " conectado\n";
    }

    std::vector<double> diferencias = {0.0};
    std::string msg_hora = std::to_string(reloj_maestro);

    for (int i = 0; i < NUM_ESCLAVOS; ++i)
    {
        send(sockets_esclavos[i], msg_hora.c_str(), msg_hora.size(), 0);
        char buffer[128] = {0};
        int bytes = recv(sockets_esclavos[i], buffer, sizeof(buffer) - 1, 0);
        if (bytes > 0)
        {
            double diff = std::stod(std::string(buffer, bytes));
            diferencias.push_back(diff);
            std::cout << "[Consulta] Esclavo #" << (i + 2) << " diferencia: "
                      << (diff >= 0 ? "+" : "") << diff << " min\n";
        }
    }

    double promedio_diff = std::accumulate(diferencias.begin(), diferencias.end(), 0.0) / diferencias.size();
    reloj_maestro += promedio_diff;

    std::cout << "\n[Ajuste Local] Promedio: " << (promedio_diff >= 0 ? "+" : "") << promedio_diff
              << " min -> Nuevo reloj maestro: " << reloj_maestro << " min\n";

    for (int i = 0; i < NUM_ESCLAVOS; ++i)
    {
        double ajuste = promedio_diff - diferencias[i + 1];
        std::string msg_ajuste = std::to_string(ajuste);
        send(sockets_esclavos[i], msg_ajuste.c_str(), msg_ajuste.size(), 0);
        std::cout << "[Envio] Ajuste a Esclavo #" << (i + 2) << ": "
                  << (ajuste >= 0 ? "+" : "") << ajuste << " min\n";
        close(sockets_esclavos[i]);
    }

    close(server_fd);
    return 0;
}