import java.lang.reflect.Field;
import java.nio.file.*;
import resaver.ProgressModel;
import resaver.ess.*;
import resaver.ess.papyrus.Papyrus;

/**
 * Cleans a Skyrim save the way ReSaver's menu does, without its window: undefined elements, unattached script instances,
 * undefined threads, created forms that no longer exist. Always writes to a new file.
 * Both names must end in ".ess": ReSaver finds the SKSE co-save by replacing that ending. Keep the ".skse" file beside the input,
 * or the output gets none and SKSE mod data is lost.
 *
 *   java -Djava.awt.headless=true -Xmx4g -cp "ReSaver.jar:lib/*" HeadlessClean.java in.ess out.ess
 */
public class HeadlessClean {
    public static void main(String[] args) throws Exception {
        if (args.length != 2) { System.err.println("usage: HeadlessClean.java in.ess out.ess"); System.exit(2); }
        Path in = Paths.get(args[0]), out = Paths.get(args[1]);
        // ReSaver names the co-save by replacing the ending "ess" with "skse". Without that ending the co-save gets the save's own name:
        // on writing, the save then overwrites it; on reading, the save itself is taken for the co-save.
        for (Path p : new Path[] {in, out})
            if (!p.toString().endsWith(".ess")) { System.err.println("refusing: " + p + " does not end in .ess"); System.exit(2); }
        for (Path p : new Path[] {out, cosave(out)})
            if (Files.exists(p)) { System.err.println("refusing: " + p + " exists, name a new file"); System.exit(2); }
        if (!Files.exists(cosave(in)))
            System.err.println("WARNING: no " + cosave(in) + ". The output gets no co-save: SKSE mod data is LOST if the save had one.");
        var res = ESS.readESS(in, new ModelBuilder(new ProgressModel()));
        // ReSaver 6.0.467 has no getter for the save in its Result, although the source jar shows one: take the field.
        ESS ess = null;
        for (Field f : res.getClass().getDeclaredFields())
            if (ESS.class.isAssignableFrom(f.getType())) { f.setAccessible(true); ess = (ESS) f.get(res); break; }
        if (ess == null) throw new RuntimeException("no ESS field in the Result of ESS.readESS");
        System.out.println("loaded, broken=" + ess.isBroken() + " truncated=" + ess.isTruncated());
        Papyrus pap = ess.getPapyrus();
        int undefined = pap.removeUndefinedElements().size();
        int unattached = pap.removeUnattachedInstances().size();
        int threads = pap.terminateUndefinedThreads().size();
        int created = ess.removeNonexistentCreated().size();
        System.out.println("removed: undefined=" + undefined + " unattached=" + unattached + " threads=" + threads + " created=" + created);
        ESS.writeESS(ess, out, false);
        System.out.println("wrote " + out + " (" + Files.size(out) + " bytes)");
    }

    private static Path cosave(Path save) {
        String name = save.getFileName().toString();
        return save.resolveSibling(name.substring(0, name.length() - ".ess".length()) + ".skse");
    }
}
