# Series Parallel Routes

Dependency-free max-flow and min-cut certificates for two-terminal directed
series-parallel networks. Query the millionth route without enumerating the
first 999,999. Python 3.10+; MIT.

A network is a postfix sequence. An edge is a pair of a distinct nonempty name
and a nonnegative integer capacity. S composes left then right, joining the
first sink to the second source. P puts two networks in parallel by identifying
their sources and sinks. Each subnetwork has its own edges and interior vertices.

    >>> from series_parallel_routes import Network
    >>> net = Network([("rail", 2), ("bus", 3), "P", ("ferry", 4), "S"])
    >>> net.value
    4
    >>> net.cut()
    ('ferry',)
    >>> net.route(2)
    (('bus', 0), ('ferry', 2))

Routes are indexed from zero and list (edge name, capacity slot) in travel order.
Different route indices never use the same slot; they may share a physical edge.
Both cut edges and individual route certificates are returned as immutable tuples.
The model is not an arbitrary graph solver: shared edges, cross-links and directed
cycles cannot be encoded as independent subexpressions.

In series, every unit must pass both components. Pair equally indexed units up
to the smaller flow; disconnect the component of smaller capacity, preferring
the left on ties. In parallel, concatenate the two flow lists and take both cuts.
These constructions certify matching upper and lower bounds inductively.
Building takes linear storage and a linear number of arithmetic operations in
the token count. The flow value is cached. Cut and route queries visit at most
the entire expression once, using iterative stacks. Capacities stay as integers;
their magnitudes affect arithmetic costs, not the number of entries.

Run `python3 -B -m unittest -q` and `python3 -B -m doctest README.md *.py`.
Tests enumerate all 3,477 ordered binary expressions on one to four sequentially
named edges with capacities 0, 1 or 2. They compare against exhaustive path and
edge-subset expansion and check every capacity slot, plus deep and large examples.
