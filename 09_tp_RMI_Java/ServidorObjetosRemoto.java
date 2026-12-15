import java.rmi.Naming;

public class ServidorObjetosRemoto {
    public ServidorObjetosRemoto() {
    }

    public void ActivarObjetos() {
        try {
            InfoClientes infoClientes = new InfoClientes();
            Naming.rebind("rmi://127.0.0.1:1099/InfoClientes", infoClientes);
            System.out.println("[ServidorObjetosRemoto] Objeto 'InfoClientes' activo y registrado en rmiregistry (puerto 1099).");
        } catch (Exception e) {
            System.out.println("\nERROR en Server: " + e);
            e.printStackTrace();
        }
    }
}
