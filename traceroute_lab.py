
from socket import *
import os
import sys
import struct
import time
import select

ICMP_ECHO_REQUEST = 8

ICMP_CODE = 0

MAX_HOPS = 30

TIMEOUT = 2.0

TRIES = 2

# This function here is used to  calculate  thee checksum which is used for the ICMP packet header.
def checksum(source_string):
    sum = 0
    countTo = (len(source_string) // 2) * 2
    count = 0

    # implemented to loop through the source stringg twoo bytes at a time and then add ot to the sum.
    while count < countTo:
        thisVal = source_string[count + 1] * 256 + source_string[count]
        sum = sum + thisVal
        sum = sum & 0xffffffff
        count += 2

    # Here will add the last byte, if the total number of bytes is odd.
    if countTo < len(source_string):
        sum += source_string[len(source_string) - 1]
        sum = sum & 0xffffffff

    # Folds the  the 32bit sum to 16 bits and  then it will execute t the one's complement.
    sum = (sum >> 16) + (sum & 0xffff)
    sum += (sum >> 16)
    answer = ~sum & 0xffff
    answer = answer >> 8 | (answer << 8 & 0xff00)
    return answer

# This function here is used to  eseentially build an ICMP Echo Request packet with the correct header and data.
def build_packet():
    myChecksum = 0

    # Gets the process ID and makes sure  it is within 16 bits.
    ID = os.getpid() & 0xFFFF

    # This creates the initial ICMP header with a checksum of 0 .
    header = struct.pack("bbHHh", ICMP_ECHO_REQUEST, ICMP_CODE, myChecksum, ID, 1)

    # Here packs  the currentt time as the data payload
    data = struct.pack("d", time.time())

    # implemented to calculatee the checksum of the  header and data combined.
    myChecksum = checksum(header + data)

    # This will create the final header using the correct checksum in  the networks byte order.
    header = struct.pack("bbHHh", ICMP_ECHO_REQUEST, ICMP_CODE, htons(myChecksum), ID, 1)

    # Here combines thee header and data to form the complete packet
    packet = header + data
    return packet

# This function will do aa traceroute to the  hostname.
def get_route(hostname):
    timeLeft = TIMEOUT

    # This will print an initial message with the destination and the  maximum hops.
    print(f"\nTraceroute to {hostname}, max hops: {MAX_HOPS}")

    # the loop over each TTL valuee from 1 to MAX_HOPS.
    for ttl in range(1, MAX_HOPS + 1):

        # Here it will retry the request a certain number of times.
        for tries in range(TRIES):
            try:
                # This is wheni i get thee IP address of the hostname
                destAddr = gethostbyname(hostname)

                # Creates a raw socket usingg the ICMP protocol.
                mySocket = socket(AF_INET, SOCK_RAW, IPPROTO_ICMP)
            except PermissionError:
                # If it is not run with admin privileges, thenn print an error and exit message.
                print("ERROR: Run this script with administrator privileges.")
                sys.exit()

            # This will sets the TTL for the IP packet.
            mySocket.setsockopt(IPPROTO_IP, IP_TTL, struct.pack('I', ttl))

            # This also will let a timeout forr receiving data on the socket.
            mySocket.settimeout(TIMEOUT)

            try:
                # Here builds the ICMP Echo Request packet.
                packet = build_packet()

                # Sends the packet to the target hostname.
                mySocket.sendto(packet, (hostname, 0))
                t = time.time()

                # Records the time and  the wait for a response using select.
                startedSelect = time.time()
                whatReady = select.select([mySocket], [], [], timeLeft)
                howLongInSelect = time.time() - startedSelect

                #  and If no response was received, itt will print a timeout message.
                if whatReady[0] == []:
                    print(f"{ttl:2d}   *        *        *    Request timed out.")
                    continue

                # kThis implementation is used to receives the ICMP reply and get the address of the sender.
                recvPacket, addr = mySocket.recvfrom(1024)
                timeReceived = time.time()

                # Takes out and unpack the ICMP header from the received packet.
                icmpHeader = recvPacket[20:28]
                types, code, checksum_recv, packetID, sequence = struct.unpack("bbHHh", icmpHeader)

                # Checks the type of ICMP responsess to understand and know the result.
                if types == 11 or types == 3 or types == 0:
                    bytes = struct.calcsize("d")

                    # Unpack the time the packet was sent from the payload.
                    timeSent = struct.unpack("d", recvPacket[28:28 + bytes])[0]

                    # Prints  the round trip time and IP address of the responder.
                    print(f"{ttl:2d}   rtt={(timeReceived - t)*1000:.0f} ms    {addr[0]}")

                    #  and If thee destination is reached a type of  0 then  stop the  tracing.
                    if types == 0:
                        return
                else:
                    # Handles the  unexpected ICMP response types.
                    print(f"{ttl:2d}   Unexpected ICMP type {types} received from {addr[0]}")

            except timeout:
                # Here will handle the  case where the  response was not received in time.
                print(f"{ttl:2d}   *        *        *    Request timed out.")
            finally:
                # This closes thee socket regardless of outcome.
                mySocket.close()

# here , this block makes sure  that the script runs only when executed directlyy and  not when it iss imported.
if __name__ == "__main__":

    # This  defines a list of target hosts to traceroute to.
    targets = ["1.1.1.1", "8.8.8.8", "mit.edu", "cs.stanford.edu"]

    # Loop over each target and perform traceroute.
    for target in targets:
        print("\n" + "=" * 50)
        print(f"Traceroute to: {target}")
        get_route(target)
