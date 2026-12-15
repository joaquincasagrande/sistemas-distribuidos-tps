import java.rmi.Naming;
import java.rmi.RemoteException;

public class ClienteLocal {
    public ClienteLocal() {
    }

    public Object getRemoteObject(String url_rmi) {
        Object obj = null;
        try {
            obj = Naming.lookup(url_rmi);
            System.out.println("[ClienteLocal] Busqueda en Server Remoto Exitosa: " + url_rmi);
        } catch (RemoteException re) {
            System.out.println("\nERROR remoto: " + re);
        } catch (Exception e) {
            System.out.println("\nERROR: " + e);
        }
        return obj;
    }
}
