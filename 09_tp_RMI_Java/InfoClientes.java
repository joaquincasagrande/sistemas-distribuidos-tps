import java.rmi.RemoteException;
import java.rmi.server.UnicastRemoteObject;
import java.util.HashMap;
import java.util.Map;

public class InfoClientes extends UnicastRemoteObject implements InfoClientesRemota {
    private final Map<Integer, String> baseClientes;

    public InfoClientes() throws RemoteException {
        super();
        baseClientes = new HashMap<>();
        baseClientes.put(101, "ID: 101 | Nombre: Juan Pablo Graciani | Email: jpablo@utn.edu.ar | Ciudad: Concepcion del Uruguay");
        baseClientes.put(102, "ID: 102 | Nombre: Joaquin Casagrande | Email: joaco@utn.edu.ar | Ciudad: Concepcion del Uruguay");
        baseClientes.put(103, "ID: 103 | Nombre: Martin Barreto | Email: martin@utn.edu.ar | Ciudad: Colon");
    }

    @Override
    public synchronized String obtenerClientePorId(int id) throws RemoteException {
        System.out.println("[Servidor RMI] Consulta recibida para cliente ID: " + id);
        return baseClientes.getOrDefault(id, "Cliente con ID " + id + " no encontrado.");
    }

    @Override
    public synchronized String listarClientes() throws RemoteException {
        System.out.println("[Servidor RMI] Solicitud de listado completo de clientes.");
        return String.join("\n", baseClientes.values());
    }

    @Override
    public synchronized String agregarCliente(int id, String nombre, String email, String ciudad) throws RemoteException {
        String registro = "ID: " + id + " | Nombre: " + nombre + " | Email: " + email + " | Ciudad: " + ciudad;
        baseClientes.put(id, registro);
        System.out.println("[Servidor RMI] Nuevo cliente registrado: " + registro);
        return "Cliente " + nombre + " (ID " + id + ") registrado correctamente.";
    }
}
