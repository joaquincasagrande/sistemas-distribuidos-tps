import java.rmi.Remote;
import java.rmi.RemoteException;

public interface InfoClientesRemota extends Remote {
    String obtenerClientePorId(int id) throws RemoteException;
    String listarClientes() throws RemoteException;
    String agregarCliente(int id, String nombre, String email, String ciudad) throws RemoteException;
}
