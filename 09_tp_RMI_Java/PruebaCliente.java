public class PruebaCliente {
    public static void main(String[] args) {
        InfoClientesRemota infoClientes;
        ClienteLocal cl = new ClienteLocal();

        String serverRemoto = (args.length > 0) ? args[0] : "127.0.0.1";
        String nombreObjetoRemoto = "InfoClientes";

        Object re = cl.getRemoteObject("rmi://" + serverRemoto + ":1099/" + nombreObjetoRemoto);
        infoClientes = (InfoClientesRemota) re;

        try {
            System.out.println("\n--- 1. Consulta de cliente particular (ID 101) ---");
            System.out.println(infoClientes.obtenerClientePorId(101));

            System.out.println("\n--- 2. Alta remota de un nuevo cliente (ID 104) ---");
            System.out.println(infoClientes.agregarCliente(104, "Lucia Fernandez", "lucia@utn.edu.ar", "Parana"));

            System.out.println("\n--- 3. Listado completo actualizado desde el servidor ---");
            System.out.println(infoClientes.listarClientes());
        } catch (Exception e) {
            System.out.println("ERROR al llamar metodos remotos: " + e);
            e.printStackTrace();
        }
    }
}
